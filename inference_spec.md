# NLP Inference Server 명세

## 입력 데이터

`enriched.jsonl`의 각 레코드:

| 필드 | 용도 |
|------|------|
| `clean_text` | 임베딩 대상 (검색) |
| `expected_questions` | 추가 임베딩 대상 (질문-청크 매핑) |
| `key_facts` | LLM context에 함께 주입 |
| `topic` | 메타데이터 필터 |
| `url`, `title` | 출처 표시 |
| `chunk_index`, `chunk_total` | 인접 청크 병합 시 사용 |

---

## 아키텍처

```
[indexing]
enriched.jsonl
    → clean_text 임베딩      → vector DB (doc store)
    → expected_questions 임베딩 → vector DB (question store)

[serving]
사용자 질문
    → 질문 임베딩
    → doc store + question store 검색 → top-k 청크
    → (선택) topic 분류 → 필터 적용
    → LLM 프롬프트 구성 (clean_text + key_facts)
    → 답변 생성
```

---

## 인덱싱 파이프라인

### 1. 임베딩

두 개의 컬렉션으로 분리:

- **doc_store**: `clean_text` 임베딩, 전체 레코드 메타데이터 포함
- **question_store**: `expected_questions` 각 항목을 개별 임베딩, `url_hash + chunk_index`로 원본 청크 참조

임베딩 모델: `BAAI/bge-m3`
- dense + sparse + multi-vector 동시 지원
- 한국어 포함 100개 언어, 8192 토큰
- FlagEmbedding 라이브러리 사용

### 2. Vector DB

**ChromaDB** (로컬, 별도 서버 불필요) 또는 **Qdrant** (스케일 필요 시)

```python
# 컬렉션 구조
doc_store:
  id: "{url_hash}_{chunk_index}"
  embedding: embed(clean_text)
  metadata: {topic, title, url, key_facts_json}
  document: clean_text

question_store:
  id: "{url_hash}_{chunk_index}_{q_idx}"
  embedding: embed(question)
  metadata: {url_hash, chunk_index}
  document: question
```

---

## 쿼리 파이프라인

### 1. 검색

```python
def retrieve(query: str, top_k: int = 5) -> list[dict]:
    q_emb = embed(query)

    # doc_store와 question_store 각각 검색
    doc_results = doc_store.query(q_emb, top_k=top_k)
    q_results = question_store.query(q_emb, top_k=top_k)

    # question_store 결과를 원본 청크로 변환 후 합산
    # 중복 제거, 점수 기준 재정렬
    return merged_top_k
```

### 2. 프롬프트 구성

```
[참고 자료]

[1] {title} ({url})
{clean_text}
핵심 정보: {key: value, ...}

[2] ...

[질문]
{question}

위 자료를 바탕으로 충남대학교 학생의 질문에 답하세요.
자료에 없는 내용은 모른다고 답하세요.
```

### 3. LLM

Ollama (`ollama generate` API) — 단일 쿼리 처리, 별도 vllm 서버 불필요

---

## API

**FastAPI** 기반:

```
GET /chat?query=장학금 신청 기간이 언제인가요?&topk=5
Response:
{
  "answer": "...",
  "sources": [
    {"title": "...", "url": "...", "topic": "장학금"}
  ]
}

GET /prompt
Response:
{
  "system_prompt": "현재 시스템 프롬프트 내용"
}

PUT /prompt
Request:
{
  "system_prompt": "새 시스템 프롬프트 내용"
}
Response:
{
  "system_prompt": "새 시스템 프롬프트 내용"
}
```

---

## 디렉토리 구조

```
NLPInference/
├── Ragdata/
│   ├── enriched.jsonl          # NLP repo에서 전송
│   ├── questions_raw.jsonl
│   └── questions_evaluated.jsonl
├── indexer.py                  # enriched.jsonl → vector DB 인덱싱
├── retriever.py                # 검색 로직
├── server.py                   # FastAPI 서버
├── config.py                   # 모델명, DB 경로 등
└── chroma_db/                  # vector DB 저장 디렉토리
```

---

## 실행 순서

```bash
# 1. 인덱싱 (enriched.jsonl 업데이트 시마다 재실행)
python indexer.py

# 2. Ollama 서버 실행 (이미 running이면 생략)
ollama serve

# 3. API 서버 실행
uvicorn server:app --host 0.0.0.0 --port 9000
```

---

## 평가 연동

`questions_evaluated.jsonl`의 `is_valid: true` 질문으로 자동 평가:

```bash
python eval.py  # 각 질문을 /chat에 던지고 LLM-as-Judge로 채점
```
