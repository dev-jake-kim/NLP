"""Step 2b: 전체 질문 생성.

100개 페르소나 × 30개 질문 = 최대 3,000개.
ThreadPoolExecutor(8) + JSONL append + resume (persona_id 기준).
"""

import argparse
import json
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests

N_QUESTIONS = 30
N_WORKERS = 8

SPEECH_STYLES = [
    "해요체로 공손하게. 예: 수강신청 기간이 언제인가요.",
    "친근하고 자연스러운 구어체로. 예: 수강신청 언제예요?",
    "편한 반말로. 예: 수강신청 기간 언제야.",
    "문자 메시지처럼 짧고 축약하여. 예: 수강신청 기간 알려줘.",
    "직접적으로 요청하듯이. 예: 수강신청 방법 알려줘.",
    "여러 항목을 나열하며. 예: 수강신청 기간이랑 방법이랑 주의사항 알려줘.",
    "상황을 설명하며 질문하듯이. 예: 수강신청을 처음 해보는데 어떻게 하면 되니?",
    "감탄이나 탄식을 섞어서. 예: 수강신청 방법을 몰라서 막막한데. 어떻게 하면 될까?",
]

LENGTH_OPTIONS = [
    "20자 이내의 짧은 질문",
    "40자 이내의 보통 길이 질문",
    "50자 이상의 상세한 질문",
]


def _persona_block(persona: dict) -> str:
    hobbies = ", ".join(persona["hobbies"]) if isinstance(persona["hobbies"], list) else persona["hobbies"]
    return (
        f"이름: {persona['name']}, 학년: {persona['year']}, 전공: {persona['major']}, 거주: {persona['residence']}\n"
        f"경제: {persona['economic_status']}\n"
        f"특수상황: {persona['special_situation']}, 진로: {persona['career_interest']}\n"
        f"성격: {persona['personality']}, 사회활동: {persona['social_life']}, 취미: {hobbies}"
    )


_SITUATION_EXAMPLE = (
    '{"situations": ['
    '"점심시간에 배가 고파서 학교 근처 식당을 찾는 중", '
    '"교양관 캠퍼스에서 강의실을 못 찾아 헤매는 중", '
    '"기숙사 인터넷이 끊겨서 수강신청을 못 할까봐 초조한 상황", '
    '"장학금 신청 마감이 내일인데 서류가 뭐가 필요한지 모르는 상황", '
    '"수강신청 직후 원하는 강의가 마감되어 대기를 걸어야 하는 상황"'
    "]}"
)


def _situation_prompt(persona: dict, n_situations: int) -> str:
    return (
        f"[페르소나 정보]\n{_persona_block(persona)}\n\n"
        f"위 학생이 실제로 처해 있을 수 있는 구체적이고 일상적인 캠퍼스 생활 상황 {n_situations}가지를 JSON으로 출력하세요.\n"
        f"학사, 수강신청, 장학금, 기숙사, 졸업, 시설, 식당, 동아리, 오락 등 다양한 영역에서 고르게 선택하세요.\n\n"
        f"출력 형식 예시:\n{_SITUATION_EXAMPLE}\n\n"
        f'반드시 situations 키를 가진 JSON으로만 응답하세요: {{"situations": ["상황1", "상황2", ...]}}'
    )


def _questions_prompt(persona: dict, situation: str, speech_style: str, length_option: str) -> str:
    return (
        f"[페르소나 정보]\n{_persona_block(persona)}\n\n"
        f"[현재 상황]\n{situation}\n\n"
        f"[질문 작성 규칙]\n"
        f"- 질문 대상은 충남대학교 챗봇임.\n"
        f"- 기본 어투는 반말. 해요체 스타일일 때만 문장 끝에 요를 붙임.\n"
        f"- 선택된 어투: {speech_style}\n"
        f"- 질문 길이: {length_option}.\n"
        f"- 괄호 사용 금지. 소괄호, 중괄호, 대괄호 모두 쓰지 않음.\n\n"
        f"위 상황에서 이 학생이 충남대학교 챗봇에게 물어볼 법한 질문 3개를 생성하세요.\n"
        f"학교 생활(학사, 수강신청, 장학금, 기숙사, 졸업, 시설, 동아리 등)과 관련된 질문이어야 합니다.\n"
        f"이 학생의 성격과 생활 방식이 자연스럽게 반영된 질문이면 더 좋습니다.\n"
        f'JSON으로만 응답: {{"questions": ["질문1", "질문2", "질문3"]}}'
    )


def _call_api(base_url: str, model: str, prompt: str, temperature: float, timeout: int = 300) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_tokens": 2048,
        "temperature": temperature,
    }
    last_exc: Exception = RuntimeError("unreachable")
    for _ in range(3):
        resp = requests.post(f"{base_url}/v1/chat/completions", json=payload, timeout=timeout)
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"]
        try:
            json.loads(raw)  # validate
            return raw
        except json.JSONDecodeError as e:
            last_exc = e
    raise last_exc


def _load_done_ids(path: Path) -> set[int]:
    if not path.exists():
        return set()
    done: set[int] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            done.add(json.loads(line)["persona_id"])
    return done


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--temperature", type=float, required=True, help="질문 생성 temperature")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--model", default="LGAI-EXAONE/EXAONE-Deep-32B")
    parser.add_argument("--limit", type=int, default=None, help="처리할 페르소나 수 제한")
    args = parser.parse_args()

    eval_dir = Path(__file__).parent
    out_dir = eval_dir / "output"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "questions_raw.jsonl"
    log_path = out_dir / "process_log.md"

    personas_path = out_dir / "personas.jsonl"
    if not personas_path.exists():
        raise FileNotFoundError("personas.jsonl 없음. generate_personas.py 먼저 실행하세요.")
    personas = [json.loads(l) for l in personas_path.read_text(encoding="utf-8").splitlines() if l.strip()]

    done_ids = _load_done_ids(out_path)
    work = [p for p in personas if p["id"] not in done_ids]
    if args.limit:
        work = work[:args.limit]

    print(f"처리 대상: {len(work)}개 페르소나 (temperature={args.temperature}, 건너뜀: {len(done_ids)}개)")

    success = 0
    failed = 0
    lock = threading.Lock()

    with open(out_path, "a", encoding="utf-8") as f:

        def _process(persona: dict) -> None:
            nonlocal success, failed
            pid = persona["id"]
            n_situations = N_QUESTIONS // 3
            try:
                # Step 1: 상황 list-up
                raw1 = _call_api(args.base_url, args.model, _situation_prompt(persona, n_situations), args.temperature)
                situations = json.loads(raw1).get("situations") or []
                # Step 2: 상황별로 질문 3개씩
                speech_style = random.choice(SPEECH_STYLES)
                length_option = random.choice(LENGTH_OPTIONS)
                all_questions: list[tuple[str, str, str]] = []  # (question, situation, raw_output)
                for situ in situations:
                    raw2 = _call_api(args.base_url, args.model, _questions_prompt(persona, situ, speech_style, length_option), args.temperature)
                    qs = json.loads(raw2).get("questions") or []
                    for q in qs[:3]:
                        all_questions.append((q, situ, raw2))
                now = datetime.now().isoformat(timespec="seconds")
                with lock:
                    for idx, (q, situ, raw2) in enumerate(all_questions):
                        row = {
                            "id": f"p{pid:03d}_q{idx:02d}",
                            "persona_id": pid,
                            "question": q,
                            "speech_style": speech_style,
                            "length_option": length_option,
                            "situation": situ,
                            "situations": situations,
                            "raw_llm_output": raw2,
                            "generated_at": now,
                        }
                        f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    success += 1
                    print(f"  p{pid:03d} ({persona['name']}) ✓ {len(all_questions)}개")
            except Exception as e:
                with lock:
                    failed += 1
                    print(f"  p{pid:03d} ({persona['name']}) 실패: {e}")

        with ThreadPoolExecutor(max_workers=N_WORKERS) as executor:
            futures = [executor.submit(_process, p) for p in work]
            for _ in as_completed(futures):
                pass

    total_lines = sum(1 for l in out_path.read_text(encoding="utf-8").splitlines() if l.strip())
    print(f"\n완료: 성공 {success} / 실패 {failed} / 누적 질문 {total_lines}개")

    log_entry = (
        f"## Step 2b: 전체 질문 생성 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n"
        f"**temperature**: {args.temperature}  **모델**: {args.model}\n"
        f"**이번 실행**: 페르소나 {len(work)}개 처리 → 성공 {success} / 실패 {failed}\n"
        f"**누적 질문 수**: {total_lines}개 → `eval/questions_raw.jsonl`\n\n---\n"
    )
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    print("process_log.md 업데이트 완료")


if __name__ == "__main__":
    main()
