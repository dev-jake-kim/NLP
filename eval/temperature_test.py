"""Step 2a: 온도별 질문 생성 테스트.

personas.jsonl에서 20개 무작위 추출 → 5가지 temperature × 20 페르소나 × 3 질문
결과를 eval/temperature_test/temp_{t}.jsonl 에 저장 (한 줄 = 한 질문).
온도 선택은 사용자가 직접 판단.
"""

import argparse
import json
import random
from datetime import datetime
from pathlib import Path

import requests

TEMPERATURES = [0.5, 0.7, 0.9, 1.1, 1.3]
N_PERSONAS = 20
N_QUESTIONS = 3

SPEECH_STYLES = [
    "격식체로 정중하게. 예: 수강신청 기간을 알려 주시겠습니까.",
    "해요체로 공손하게. 예: 수강신청 기간이 언제인가요.",
    "친근하고 자연스러운 구어체로. 예: 수강신청 언제예요.",
    "편한 반말로. 예: 수강신청 기간 언제야.",
    "문자 메시지처럼 짧고 축약하여. 예: 수강신청 기간 알려줘.",
    "걱정이나 불안을 담아서. 예: 혹시 수강신청을 놓치면 어떻게 되나요.",
    "직접적으로 요청하듯이. 예: 수강신청 방법 알려줘.",
    "여러 항목을 나열하며. 예: 수강신청 기간이랑 방법이랑 주의사항 알려줘요.",
    "상황을 설명하며 질문하듯이. 예: 수강신청을 처음 해보는데 어떻게 하면 되나요.",
    "감탄이나 탄식을 섞어서. 예: 수강신청 방법을 몰라서 막막한데요. 어떻게 하면 될까요.",
]

LENGTH_OPTIONS = [
    "20자 이내의 짧은 질문",
    "40자 이내의 보통 길이 질문",
    "50자 이상의 상세한 질문",
]


def _question_prompt(persona: dict, n: int, speech_style: str, length_option: str) -> str:
    hobbies = ", ".join(persona["hobbies"]) if isinstance(persona["hobbies"], list) else persona["hobbies"]
    return (
        f"[페르소나 정보]\n"
        f"이름: {persona['name']}, 학년: {persona['year']}, 전공: {persona['major']}, 거주: {persona['residence']}\n"
        f"경제: {persona['economic_status']}\n"
        f"특수상황: {persona['special_situation']}, 진로: {persona['career_interest']}\n"
        f"성격: {persona['personality']}, 사회활동: {persona['social_life']}, 취미: {hobbies}\n\n"
        f"[질문 작성 규칙]\n"
        f"- 질문 대상은 충남대학교 챗봇임.\n"
        f"- 기본 어투는 반말. 해요체 스타일일 때만 문장 끝에 요를 붙임.\n"
        f"- 선택된 어투: {speech_style}\n"
        f"- 질문 길이: {length_option}.\n"
        f"- 괄호 사용 금지. 소괄호, 중괄호, 대괄호 모두 쓰지 않음.\n\n"
        f"위 학생이 충남대학교 챗봇에게 물어볼 법한 질문 {n}개를 생성하세요.\n"
        f"학교 생활(학사, 수강신청, 장학금, 기숙사, 졸업, 시설, 동아리 등)과 관련된 질문이어야 합니다.\n"
        f"이 학생의 성격과 생활 방식이 자연스럽게 반영된 질문이면 더 좋습니다.\n\n"
        f'JSON으로만 응답: {{"questions": ["질문1", "질문2", ...]}}'
    )


def _call_api(base_url: str, model: str, prompt: str, temperature: float, timeout: int = 300) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_tokens": 512,
        "temperature": temperature,
    }
    resp = requests.post(f"{base_url}/v1/chat/completions", json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--model", default="LGAI-EXAONE/EXAONE-Deep-32B")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    eval_dir = Path(__file__).parent
    out_dir = eval_dir / "output"
    out_dir.mkdir(exist_ok=True)
    temp_dir = out_dir / "temperature_test"
    temp_dir.mkdir(exist_ok=True)
    log_path = out_dir / "process_log.md"

    personas_path = out_dir / "personas.jsonl"
    if not personas_path.exists():
        raise FileNotFoundError("personas.jsonl 없음. generate_personas.py 먼저 실행하세요.")
    all_personas = [json.loads(l) for l in personas_path.read_text(encoding="utf-8").splitlines() if l.strip()]

    random.seed(args.seed)
    sampled = random.sample(all_personas, N_PERSONAS)
    persona_ids = [p["id"] for p in sampled]
    print(f"추출된 페르소나 {N_PERSONAS}개: ID {persona_ids}")

    total = len(TEMPERATURES) * N_PERSONAS
    done = 0
    failed = 0

    for temp in TEMPERATURES:
        out_path = temp_dir / f"temp_{temp}.jsonl"
        # resume: 이미 있는 persona_id 확인
        done_ids: set[int] = set()
        if out_path.exists():
            for line in out_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    done_ids.add(json.loads(line)["persona_id"])

        with open(out_path, "a", encoding="utf-8") as f:
            for persona in sampled:
                pid = persona["id"]
                if pid in done_ids:
                    done += N_QUESTIONS
                    continue
                speech_style = random.choice(SPEECH_STYLES)
                length_option = random.choice(LENGTH_OPTIONS)
                prompt = _question_prompt(persona, N_QUESTIONS, speech_style, length_option)
                try:
                    raw = _call_api(args.base_url, args.model, prompt, temp)
                    parsed = json.loads(raw)
                    questions = parsed.get("questions") or []
                    for q in questions[:N_QUESTIONS]:
                        row = {
                            "temperature": temp,
                            "persona_id": pid,
                            "name": persona["name"],
                            "year": persona["year"],
                            "major": persona["major"],
                            "speech_style": speech_style,
                            "length_option": length_option,
                            "question": q,
                        }
                        f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    done += len(questions[:N_QUESTIONS])
                    print(f"[temp={temp}] p{pid} ({persona['name']}) ✓  ({done}/{total * N_QUESTIONS})")
                except Exception as e:
                    failed += 1
                    print(f"[temp={temp}] p{pid} 실패: {e}")

    # process_log 기록
    file_list = "\n".join(f"- `eval/temperature_test/temp_{t}.jsonl`" for t in TEMPERATURES)
    log_entry = (
        f"## Step 2a: Temperature 테스트 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n"
        f"**추출 페르소나**: {N_PERSONAS}개 (seed={args.seed}, ID: {persona_ids})\n"
        f"**온도**: {TEMPERATURES}\n"
        f"**생성 시도**: {done}개 질문 / 실패: {failed}건\n\n"
        f"### 결과 파일\n\n{file_list}\n\n"
        f"→ 각 파일을 직접 확인 후 최적 temperature를 선택하세요.\n\n---\n"
    )
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    print(f"\n완료. 결과: {temp_dir}/")
    print("process_log.md 업데이트 완료")


if __name__ == "__main__":
    main()
