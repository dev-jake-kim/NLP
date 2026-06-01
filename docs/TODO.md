# TODO

## Stage 3 청킹 방법 개선

### 현재 구현 (`enricher/chunker.py`)

**전략:** 단락 단위 분할 (`\n\n` 기준)
- PDF (`pdf_local` / `pdf_web`): `pdf_handler.py`가 페이지별로 `\n\n`을 삽입하므로 사실상 페이지 단위로 분할됨
- 웹페이지 / 게시글 (`page` / `board`): 단락 단위로 분할

**파라미터:**
- `max_chars = 1500` — 초과 시 강제 분할
- `min_chars = 200` — 미만이면 다음 조각과 합침

**한계:**
- 문장 중간에 잘릴 수 있음 (max_chars 강제 분할 시)
- 단락 경계가 항상 의미 단위와 일치하지 않음

---

### TODO: 재귀 분할(Recursive Splitting)로 교체

분할 우선순위를 두어 의미 단위를 최대한 보존한다.

```
1순위: 단락 구분자 (\n\n)
2순위: 문장 구분자 (。 ? ! \n)
3순위: 고정 크기 (max_chars)
```

각 단계에서 max_chars 이하로 분할되면 다음 단계로 내려가지 않는다.
LangChain `RecursiveCharacterTextSplitter` 참고.

---

## QA Pair 전용 생성 단계 추가

### 현재 상태

enrich 단계에서 qa_pairs를 함께 생성하다 보니 개수가 너무 적게 나옴.
현재 enrich 출력에서 qa_pairs 필드를 제거함.

### TODO: 별도 LLM 단계로 QA Pair 대량 생성

enriched.jsonl 완성 후 별도 단계(Stage 3.5 또는 Stage 4 전처리)로 분리한다.
- 입력: enriched.jsonl의 clean_text + key_facts
- 목적: 청크당 다수의 QA 쌍 생성 (학생 구어체 질문 포함)
- 출력: qa_pairs.jsonl (RAG 인덱싱 + 파인튜닝 SFT 데이터로 활용)

---

## Stage 3 무의미 청크 필터링

### 현재 상태

필터 로직(`filter_prompt_b`) 제거됨 — 모든 청크를 그대로 enriched.jsonl에 기록.

### TODO: 별도 LLM으로 후처리 필터링

Stage 3 완료 후 별도 단계(Stage 3.5 또는 Stage 4 전처리)로 분리한다.
- 빠른 소형 모델(예: 3B~7B)로 `has_content` 판단
- enriched.jsonl에서 무의미 레코드를 제거하거나 `filtered.jsonl`로 분리
- 테스트 결과(`filter_prompt_test_results.md`) 참고 — Candidate B(이유 포함 이진 판단)가 정확도 80%로 최고
