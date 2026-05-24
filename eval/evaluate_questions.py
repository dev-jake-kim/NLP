"""Step 3: 생성된 질문 평가.

questions_raw.jsonl + personas.jsonl → is_valid 필드 추가 → questions_evaluated.jsonl
평가 완료 후 is_valid=false 30개 무작위 샘플을 sample_review.jsonl 로 저장.
"""

import argparse
import json
import random
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests

N_WORKERS = 2

_FEW_SHOT = """\
당신은 충남대학교 학생 QA 평가 전문가입니다.
학생 페르소나와 질문을 보고 질문이 유효한지 판단하세요.

[평가 기준]
- 현실성: 실제 학생이 학교 도우미에게 물어볼 만한 내용인가?
- 충남대 관련성: 학교 생활(학사, 수강, 장학, 기숙사, 시설 등)과 관련 있는가?

세 기준 모두 충족하면 is_valid: true, 하나라도 어긋나면 is_valid: false.

--- 예시 시작 ---

[페르소나 예시 1]
이름: 박민준, 학년: 1학년, 전공: 전기공학과, 거주: 기숙사
경제: 장학금수혜, 학업: 우수(4.0+), 특수상황: 없음
진로: 대학원, 성격: 내향적, 사회활동: 공부위주
취미: 코딩, 독서
현재 고민: 전공 공부와 학점 관리가 걱정됨

[질문 예시 1]
기숙사 자습실은 몇 시까지 이용할 수 있나요?
[판단 1]
{"is_valid": true, "reason": "기숙사 거주 1학년이 자연스럽게 물어볼 만한 시설 이용 질문"}

[질문 예시 2]
요즘 주식 투자하기 좋은 종목이 뭐예요?
[판단 2]
{"is_valid": false, "reason": "학교 생활과 무관한 질문으로 충남대 QA 시스템 범위 밖"}

[페르소나 예시 2]
이름: 이수연, 학년: 3학년, 전공: 국어국문학과, 거주: 자취
경제: 아르바이트병행, 학업: 보통(3.0~3.9), 특수상황: 복수전공_준비
진로: 취업, 성격: 외향적, 사회활동: 동아리활동
취미: 여행, 카페탐방
현재 고민: 복수전공 신청 방법과 아르바이트하면서 학점 유지하는 법

[질문 예시 3]
복수전공 신청은 언제 어떻게 해요?
[판단 3]
{"is_valid": true, "reason": "복수전공 준비 중인 3학년 상황에 딱 맞는 학사 질문"}

[질문 예시 4]
자취방 계약할 때 부동산 사기 피하는 법 알려줘요
[판단 4]
{"is_valid": false, "reason": "학생 생활과 관련 있어 보이지만 충남대 학교 시스템 범위를 벗어난 질문"}

--- 예시 끝 ---

이제 아래 페르소나와 질문을 평가하세요.
"""


def _eval_prompt(persona: dict, question: str) -> str:
    hobbies = ", ".join(persona["hobbies"]) if isinstance(persona["hobbies"], list) else persona["hobbies"]
    return (
        _FEW_SHOT +
        f"\n[페르소나]\n"
        f"이름: {persona['name']}, 학년: {persona['year']}, 전공: {persona['major']}, 거주: {persona['residence']}\n"
        f"경제: {persona['economic_status']}, 특수상황: {persona['special_situation']}\n"
        f"진로: {persona['career_interest']}, 성격: {persona['personality']}, 사회활동: {persona['social_life']}\n"
        f"취미: {hobbies}\n\n"
        f"[질문]\n{question}\n\n"
        f'JSON으로만 응답: {{"is_valid": true 또는 false, "reason": "한 줄 이유"}}'
    )


def _call_api(base_url: str, model: str, prompt: str, timeout: int = 300) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_tokens": 256,
        "temperature": 0.1,
    }
    last_exc: Exception = RuntimeError("unreachable")
    for _ in range(3):
        resp = requests.post(f"{base_url}/v1/chat/completions", json=payload, timeout=timeout)
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"]
        try:
            json.loads(raw)
            return raw
        except json.JSONDecodeError as e:
            last_exc = e
    raise last_exc


def _load_done_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    done: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            done.add(json.loads(line)["id"])
    return done


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--model", default="Qwen/Qwen3.5-35B-A3B")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--sample-seed", type=int, default=42)
    args = parser.parse_args()

    eval_dir = Path(__file__).parent
    out_dir = eval_dir / "output"
    out_dir.mkdir(exist_ok=True)
    raw_path = out_dir / "questions_raw.jsonl"
    out_path = out_dir / "questions_evaluated.jsonl"
    sample_path = out_dir / "sample_review.jsonl"
    log_path = out_dir / "process_log.md"

    if not raw_path.exists():
        raise FileNotFoundError("questions_raw.jsonl 없음. generate_questions.py 먼저 실행하세요.")

    personas_path = out_dir / "personas.jsonl"
    personas = {
        p["id"]: p
        for p in (json.loads(l) for l in personas_path.read_text(encoding="utf-8").splitlines() if l.strip())
    }

    questions = [json.loads(l) for l in raw_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    done_ids = _load_done_ids(out_path)
    work = [q for q in questions if q["id"] not in done_ids]
    if args.limit:
        work = work[:args.limit]

    print(f"처리 대상: {len(work)}개 질문 (건너뜀: {len(done_ids)}개)")

    success = 0
    failed = 0
    lock = threading.Lock()

    with open(out_path, "a", encoding="utf-8") as f:

        def _process(q: dict) -> None:
            nonlocal success, failed
            persona = personas.get(q["persona_id"])
            if not persona:
                with lock:
                    failed += 1
                return
            prompt = _eval_prompt(persona, q["question"])
            try:
                raw = _call_api(args.base_url, args.model, prompt)
                result = json.loads(raw)
                row = {**q, "is_valid": result.get("is_valid"), "eval_reason": result.get("reason", "")}
                with lock:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    success += 1
            except Exception as e:
                with lock:
                    failed += 1
                    print(f"  {q['id']} 실패: {e}")

        with ThreadPoolExecutor(max_workers=N_WORKERS) as executor:
            futures = [executor.submit(_process, q) for q in work]
            done_count = 0
            for _ in as_completed(futures):
                done_count += 1
                if done_count % 100 == 0:
                    print(f"  진행: {done_count}/{len(work)}")

    # 결과 통계
    all_evaluated = [json.loads(l) for l in out_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    cnt = Counter(r["is_valid"] for r in all_evaluated)
    print(f"\n완료: 성공 {success} / 실패 {failed}")
    print(f"is_valid=true: {cnt[True]}  is_valid=false: {cnt[False]}")

    # is_valid=false 30개 샘플
    false_items = [r for r in all_evaluated if r.get("is_valid") is False]
    random.seed(args.sample_seed)
    sample = random.sample(false_items, min(30, len(false_items)))
    with open(sample_path, "w", encoding="utf-8") as f:
        for r in sample:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"sample_review.jsonl 저장 완료 ({len(sample)}개)")

    log_entry = (
        f"## Step 3: 질문 평가 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n"
        f"**평가 모델**: {args.model}\n"
        f"**이번 실행**: {len(work)}개 처리 → 성공 {success} / 실패 {failed}\n"
        f"**누적 결과**: is_valid=true {cnt[True]}개 / is_valid=false {cnt[False]}개\n"
        f"**sample_review.jsonl**: is_valid=false에서 {len(sample)}개 무작위 추출\n\n"
        f"→ `eval/sample_review.jsonl` 직접 확인 후 판단 결과를 이 파일에 기록하세요.\n\n---\n"
    )
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    print("process_log.md 업데이트 완료")


if __name__ == "__main__":
    main()
