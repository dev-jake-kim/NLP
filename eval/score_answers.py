"""Step 4: RAG 답변 생성 및 LLM-as-Judge 점수 평가.

questions_evaluated.jsonl (is_valid=True) → 외부 RAG API 호출 → Ollama judge 채점
→ answers_scored.jsonl
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

sys.path.insert(0, str(Path(__file__).parent.parent))
from enricher.ollama_client import VllmClient

_JUDGE_PROMPT = """\
당신은 충남대학교 학생 QA 시스템 평가 전문가입니다.
학생의 질문과 챗봇의 답변을 보고 답변 품질을 1~5점으로 평가하세요.

[점수 기준]
1: 답변 불가 ("모르겠습니다" 등) 또는 질문과 무관한 답변
2: 관련은 있지만 구체적 정보(날짜, 금액, 절차 등) 없음
3: 부분적으로 답변 (일부 정보만 제공)
4: 질문에 충분히 답변
5: 정확하고 구체적인 완전한 답변

[질문]
{question}

[답변]
{answer}

JSON으로만 응답: {{"score": 1~5, "reason": "한 줄 이유"}}"""


def _call_rag(base_url: str, question: str, top_k: int, timeout: int) -> dict:
    resp = requests.post(
        f"{base_url}/chat",
        json={"question": question, "top_k": top_k},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()


def _load_done_questions(path: Path) -> set[str]:
    if not path.exists():
        return set()
    done: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            done.add(json.loads(line)["question"])
    return done


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vllm-url", default="http://localhost:8000", help="vllm 서버 주소")
    parser.add_argument("--judge-model", default="LGAI-EXAONE/EXAONE-4.5-33B", help="judge LLM 모델명")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    out_dir = Path(__file__).parent / "output"
    evaluated_path = out_dir / "questions_evaluated.jsonl"
    out_path = out_dir / "answers_scored.jsonl"

    if not evaluated_path.exists():
        raise FileNotFoundError("questions_evaluated.jsonl 없음. evaluate_questions.py 먼저 실행하세요.")

    rag_url = os.environ.get("RAG_URL")
    if not rag_url:
        raise RuntimeError("RAG_URL 환경변수를 설정하세요. 예: export RAG_URL=http://서버주소:9000")

    judge = VllmClient(base_url=args.vllm_url, model=args.judge_model)
    if not judge.is_available():
        raise RuntimeError(f"vllm 서버에 연결할 수 없습니다: {args.vllm_url}")

    questions = [
        json.loads(l) for l in evaluated_path.read_text(encoding="utf-8").splitlines()
        if l.strip() and json.loads(l).get("is_valid") is True
    ]
    done_questions = _load_done_questions(out_path)
    work = [q for q in questions if q["question"] not in done_questions]
    if args.limit:
        work = work[:args.limit]

    print(f"처리 대상: {len(work)}개 질문 (건너뜀: {len(done_questions)}개)")

    success = 0
    failed = 0
    score_total = 0

    with open(out_path, "a", encoding="utf-8") as f:
        for i, q in enumerate(work, 1):
            try:
                rag_result = _call_rag(rag_url, q["question"], args.top_k, timeout=60)
                answer = rag_result.get("answer", "")

                prompt = _JUDGE_PROMPT.format(question=q["question"], answer=answer)
                judge_result = judge.generate_json(prompt)

                row = {
                    "question": q["question"],
                    "answer": answer,
                    "score": judge_result.get("score"),
                    "reason": judge_result.get("reason", ""),
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                success += 1
                score_total += judge_result.get("score", 0)

                if i % 50 == 0:
                    avg = score_total / success if success else 0
                    print(f"  진행: {i}/{len(work)}  평균 점수: {avg:.2f}")

            except Exception as e:
                failed += 1
                print(f"  {q['id']} 실패: {e}")

    avg_score = score_total / success if success else 0
    print(f"\n완료: 성공 {success} / 실패 {failed}")
    print(f"평균 점수: {avg_score:.2f} / 5.0")
    print(f"결과: {out_path}")


if __name__ == "__main__":
    main()
