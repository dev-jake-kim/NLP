# 평가용 QA DB 구축 실행 가이드

## 전체 흐름

```
Step 1  페르소나 생성      → eval/personas.jsonl
Step 2a 온도 테스트        → eval/temperature_test/temp_*.jsonl  (사용자가 온도 선택)
Step 2b 질문 생성          → eval/questions_raw.jsonl
Step 3  질문 평가          → eval/questions_evaluated.jsonl
```

모든 명령은 **프로젝트 루트**(`/home/jinsu/VscodeProjects/NLP`)에서 실행.

---

## Step 1 — 페르소나 생성

> Claude가 직접 생성. LLM 서버 불필요.

```bash
conda run -n NLP python eval/generate_personas.py
```

- 출력: `eval/personas.jsonl` (100개)
- 결과 자동 기록: `eval/process_log.md`

---

## Step 2a — Temperature 테스트

> EXAONE-32B 서버가 켜져 있어야 함.

```bash
# 별도 터미널에서 서버 시작 (이미 켜져 있으면 생략)
bash start_vllm.sh

# 온도 테스트 실행
conda run -n NLP python eval/temperature_test.py
```

- 출력: `eval/temperature_test/temp_0.5.jsonl` ~ `temp_1.3.jsonl`
  - 각 파일: 20 페르소나 × 3 질문 = 60줄
- **사용자가 직접** 파일을 열어 질문 품질 확인 후 온도 선택
- 선택 결과를 `eval/temperature_test/analysis.md`에 직접 기록

옵션:

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--base-url` | vllm 서버 주소 | `http://localhost:8000` |
| `--model` | 모델명 | `LGAI-EXAONE/EXAONE-Deep-32B` |
| `--seed` | 페르소나 샘플링 seed | `7` |

---

## Step 2b — 전체 질문 생성

> EXAONE-32B 서버가 켜져 있어야 함. `--temperature`는 Step 2a에서 선택한 값.

```bash
# 소량 테스트 먼저
conda run -n NLP python eval/generate_questions.py --temperature 0.9 --limit 3

# 전체 실행 (100 페르소나 × 30질문 = 최대 3,000개)
conda run -n NLP python eval/generate_questions.py --temperature 0.9
```

- 출력: `eval/questions_raw.jsonl`
- **중단 후 재실행 시 자동 resume** (완료된 persona_id 건너뜀)
- 각 페르소나당 LLM 2회 호출: 상황 list-up → 질문 생성

옵션:

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--temperature` | 질문 생성 온도 **(필수)** | — |
| `--limit` | 처리할 페르소나 수 제한 | 없음 |
| `--base-url` | vllm 서버 주소 | `http://localhost:8000` |
| `--model` | 모델명 | `LGAI-EXAONE/EXAONE-Deep-32B` |

---

## Step 3 — 질문 평가

> **모델 교체 필요.** EXAONE-32B를 내리고 평가 모델(7B급)을 올린다.

```bash
# 1. EXAONE-32B 서버 종료
pkill -f "vllm serve"

# 2. 평가 모델 시작 (기본: Qwen3.5-122B-A10B)
bash eval/start_eval_vllm.sh

# 다른 모델 사용 시
bash eval/start_eval_vllm.sh Qwen/Qwen2.5-7B-Instruct

# 3. 소량 테스트
conda run -n NLP python eval/evaluate_questions.py --limit 10

# 4. 전체 실행
conda run -n NLP python eval/evaluate_questions.py
```

- 출력: `eval/questions_evaluated.jsonl` (`is_valid` 필드 추가)
- 완료 후 `eval/sample_review.jsonl` 자동 생성 (is_valid=false에서 30개 샘플)
- **중단 후 재실행 시 자동 resume**
- **사용자가 직접** `sample_review.jsonl` 확인 후 판단 결과를 `process_log.md`에 기록

옵션:

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--limit` | 처리할 질문 수 제한 | 없음 |
| `--base-url` | vllm 서버 주소 | `http://localhost:8000` |
| `--model` | 평가 모델명 | `Qwen/Qwen3.5-122B-A10B-GPTQ-Int4` |

---

## 출력 파일 구조

```
eval/
├── personas.jsonl               # 100개 페르소나
├── temperature_test/
│   ├── temp_0.5.jsonl           # 온도별 샘플 질문 (60줄씩)
│   ├── temp_0.7.jsonl
│   ├── temp_0.9.jsonl
│   ├── temp_1.1.jsonl
│   ├── temp_1.3.jsonl
│   └── analysis.md              # 사용자가 직접 작성
├── questions_raw.jsonl          # 생성된 전체 질문
├── questions_evaluated.jsonl    # is_valid 필드 포함
├── sample_review.jsonl          # is_valid=false 30개 샘플
└── process_log.md               # 전 과정 자동 기록
```

### questions_raw.jsonl 레코드 형식

```json
{
  "id": "p001_q03",
  "persona_id": 1,
  "question": "기숙사 인터넷 신청은 어떻게 하나요?",
  "situations": ["기숙사 입사 첫날 인터넷 연결이 안 되는 상황", ...],
  "raw_llm_output": "{\"questions\": [...]}",
  "generated_at": "2026-05-24T10:00:00"
}
```

### questions_evaluated.jsonl 레코드 형식

```json
{
  "id": "p001_q03",
  "persona_id": 1,
  "question": "기숙사 인터넷 신청은 어떻게 하나요?",
  "is_valid": true,
  "eval_reason": "기숙사 거주 학생이 입사 초기에 자연스럽게 물어볼 만한 질문"
}
```
