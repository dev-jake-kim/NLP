# QA Pair 생성 리서치

충남대 QA 시스템을 위한 synthetic QA pair 대량 생성 방법 조사.  
목적: enriched.jsonl의 `clean_text` / `key_facts` / `expected_questions`를 입력으로 QA 쌍을 대량 생성하여 RAG 인덱싱 품질 향상 + 소형 LLM(7B) SFT 파인튜닝 데이터 확보.

---

## 논문

### 1. Self-Instruct / Alpaca (Stanford / Meta, 2023)

**방법**
- 시드 예시 175개를 손으로 작성
- LLM(text-davinci-003)이 시드를 보고 instruction-response 쌍 52,000개 자동 생성
- 생성 데이터로 LLaMA 7B SFT

**이 프로젝트 적용 포인트**
- 도메인 특화 시드(학사, 수강신청, 장학금 등 카테고리별 10~20쌍)를 직접 작성
- EXAONE-32B로 유사한 QA를 대량 생성하는 부트스트래핑에 활용 가능

**주의**
- 시드 품질이 낮으면 전체 품질이 낮아짐. 시드는 직접 검수 필수
- 도메인 편향 발생 가능(시드가 특정 주제에 몰릴 경우)

---

### 2. SimRAG: Self-Improving RAG for Specialized Domains (2024)

**출처**: [arXiv:2410.17952](https://arxiv.org/pdf/2410.17952)

**방법**
- 도메인 문서로 synthetic QA 생성 → RAG용 LLM 파인튜닝
- 파인튜닝된 모델로 더 나은 QA 재생성 → 반복(self-improving loop)
- 도메인 특화 QA task에 LLM을 파인튜닝하는 것이 핵심

**이 프로젝트 적용 포인트**
- `clean_text`로 1라운드 QA 생성 → 7B 모델 파인튜닝 → 파인튜닝 모델로 2라운드 QA 생성
- 콜드스타트용 초기 데이터는 EXAONE-32B 사용 권장

**주의**
- 첫 라운드 품질이 낮아도 반복하면 개선됨
- 반복 횟수 증가할수록 도메인 편향 심화 가능

---

### 3. CRAFT: Corpus Retrieval and Augmentation for Fine-Tuning (2024)

**출처**: [arXiv:2409.02098](https://arxiv.org/pdf/2409.02098)

**방법**
- 대규모 비정형 말뭉치에서 유사한 예시를 벡터 검색으로 찾음
- 찾은 예시를 LLM으로 task-specific 형식(QA)으로 재구성
- 생물학/의학 QA, 상식 QA, 요약 등 4개 태스크에서 효과 검증

**이 프로젝트 적용 포인트**
- `expected_questions`를 쿼리로 삼아 유사한 청크를 검색 → 추가 QA 생성
- 이미 만들어진 `key_facts`를 시드로 활용 가능

**주의**
- 검색 품질이 낮으면 엉뚱한 청크 기반으로 QA가 생성됨
- 임베딩 모델 품질이 중요

---

### 4. Multi-Stage Domain-Grounded Synthetic Data Generation (통신 도메인, 2025)

**출처**: [arXiv:2509.25736](https://arxiv.org/pdf/2509.25736)

**방법**
- 3단계 파이프라인: Retriever → Base Generator → Refinement Model
- 지식 그래프에서 관련 컨텍스트 검색 → QA 후보 생성 → refinement 모델로 답변 개선
- 인간 레이블링 불필요한 완전 자동화 파이프라인

**이 프로젝트 적용 포인트**
- Stage 3.5 설계 직접 참고 가능
- "청크 선택 → EXAONE-32B QA 생성 → 소형 필터 모델 품질 검증" 3단계 구성

**주의**
- Refinement 단계도 LLM이라 추가 연산 비용 발생
- 통신 도메인 논문이므로 한국어 대학 도메인에는 프롬프트 조정 필요

---

### 5. Structured Chain-of-Thought (SCoT) for QA Generation (ACL 2024 Findings)

**출처**: [arXiv:2402.11770](https://arxiv.org/pdf/2402.11770)

**방법**
- QA 생성 과정을 State Machine으로 분해
- "문서 읽기 → 핵심 정보 추출 → 질문 생성 → 답변 검증" 단계를 프롬프트에 명시
- 단계별로 전용 상태(state)를 두어 hallucination 억제

**이 프로젝트 적용 포인트**
- 프롬프트 설계 시 한 번에 QA를 요청하지 않고 단계를 분리
  ```
  1단계: 아래 텍스트에서 사실 정보 5개를 추출하라
  2단계: 각 사실에 대해 학생이 물어볼 질문을 만들어라
  3단계: 각 질문의 답을 원문에서 찾아 기술하라
  ```
- Hallucination이 최대 16.8% 감소

**주의**
- 프롬프트가 길어져 토큰 비용 증가 (현재 8192 토큰 한도에 영향)
- JSON 출력 강제와 함께 쓸 경우 파싱 실패율 상승 가능

---

### 6. DataMorgana: Diverse Q&A Benchmark Generation (2025)

**출처**: [arXiv:2501.12789](https://arxiv.org/pdf/2501.12789)

**방법**
- 질문 유형을 명시적으로 분류하여 유형별 다른 생성 전략 사용
  - 사실형, 비교형, 다단계 추론형, 가정형 등
- SIGIR 2025 LiveRAG 챌린지 평가용 QA 벤치마크 생성 도구

**이 프로젝트 적용 포인트**
- 충남대 QA는 사실형(일정, 금액, 절차)에 치중될 위험 있음
- 유형 다양화 예시:
  - 가정형: "수강정정 기간을 놓치면 어떻게 되나요?"
  - 비교형: "수강정정과 수강취소의 차이가 뭔가요?"
  - 절차형: "휴학 신청 순서를 알려주세요"
- 질문 유형 다양화 → 평가 데이터셋 커버리지 향상

**주의**
- 유형 다양화는 복잡한 프롬프트를 요구 → 한 번에 한 유형씩 생성 권장
- 도메인에 따라 일부 유형(다단계 추론)은 충남대 데이터에 적합하지 않을 수 있음

---

### 7. SYNQA: Context Attribution 기반 QA 생성 (2025)

**출처**: [arXiv:2504.05317](https://arxiv.org/pdf/2504.05317)

**방법**
- QA 생성 시 "어떤 문장이 근거인지(attribution)"를 명시하도록 LLM에게 요구
- 근거 없는 QA는 자동으로 필터링
- LLM의 텍스트 생성 강점을 활용하면서 명확한 attribution 경로 확보

**이 프로젝트 적용 포인트**
- `key_facts`의 각 항목을 attribution으로 활용: "이 key_fact를 근거로 질문을 만들어라"
- Hallucination 억제 효과

**주의**
- Attribution 지시를 JSON 출력에 포함하면 구조가 복잡해져 파싱 실패율 증가
- Attribution 필드는 내부 검증용으로만 사용하고 최종 저장 시 제외 권장

---

## 실전 블로그 / 가이드

### 8. HuggingFace RAG Evaluation Cookbook

**출처**: [huggingface.co/learn/cookbook/rag_evaluation](https://huggingface.co/learn/cookbook/en/rag_evaluation)  
**저자**: Aymeric Roucher (HuggingFace)

**방법**
- 청크 → LLM으로 factoid QA 생성
- 생성된 QA를 **3가지 LLM 필터**로 품질 검증:
  1. **groundedness** (1~5점): 답변이 원문에 근거하는가?
  2. **relevance** (1~5점): 질문이 문서 주제와 관련 있는가?
  3. **standalone** (1~5점): 질문만 봐도 문맥 없이 이해 가능한가?
- 3개 모두 4점 이상인 QA만 최종 저장

**핵심 인사이트 (시행착오 포함)**
- 필터 통과율이 약 50%이므로 목표 수량의 2배 이상 생성 필요
- standalone 필터를 빠뜨리면 "위 내용에서 알 수 있듯이~" 같은 쓸모없는 질문 다수 포함
- 청크 크기(200~512 토큰) 조정이 QA 품질에 가장 큰 영향
- 필터 점수를 rationale(이유)과 함께 출력하게 하면 LLM 판단의 일관성 향상

**주의**
- 필터도 LLM 호출이므로 청크당 4회 LLM 호출(생성 1회 + 필터 3회) 발생
- 필터 LLM을 소형 모델(3B~7B)로 쓰면 비용 절감 가능

---

### 9. Private Synthetic Data Generation (HuggingFace Blog)

**출처**: [huggingface.co/blog/daqc/private-synthetic-data-generation](https://huggingface.co/blog/daqc/private-synthetic-data-generation)  
**도구**: Argilla + Ollama

**방법**
- 완전 로컬 환경(외부 API 없음)에서 RAG용 QA 생성
- RAG 데이터는 `question` / `answer` / `context` 3개 필드로 구성
- retrieval용 데이터와 reranking용 데이터를 분리 생성

**핵심 인사이트**
- 외부 API 없이 로컬 LLM만 사용하는 이 프로젝트 구조에 바로 적용 가능
- context 필드(= clean_text)를 같이 저장해두면 나중에 RAG 인덱싱 시 활용도 높음

**주의**
- Argilla/Ollama 기반 코드라 vllm 환경에서는 클라이언트 코드 수정 필요
- 대용량 처리 시 Argilla 대신 단순 JSONL 저장으로 대체 권장

---

## 적용 설계안

현재 데이터(`clean_text` + `key_facts` + `expected_questions`)로 할 수 있는 가장 실용적인 파이프라인:

```
입력: enriched.jsonl (clean_text, key_facts, expected_questions)

Step 1. QA 생성 (EXAONE-32B)
  - key_facts 기반 사실형 QA  → 근거 명확, hallucination 낮음
  - expected_questions 기반 구어체 QA  → RAG 검색 다양성 향상
  - 질문 유형 다양화 (사실형 / 비교형 / 가정형 / 절차형)
  - SCoT 방식: 단계를 분리하여 프롬프트 구성

Step 2. 품질 필터 (소형 모델 3B~7B 또는 EXAONE-32B)
  - groundedness: 원문 근거 있는가?
  - relevance: 충남대 학생 생활과 관련 있는가?
  - standalone: 질문만 봐도 이해 가능한가?
  - 3개 모두 통과한 QA만 저장

Step 3. 저장
  - 출력: data/knowledge/qa_pairs.jsonl
  - 필드: url_hash, chunk_index, question, answer, question_type, context(clean_text)
```

### 예상 산출물 구조

```json
{
  "url_hash": "3f8a1b2c",
  "chunk_index": 0,
  "question_type": "factual",
  "question": "2026년 2학기 수강신청 기간은 언제인가요?",
  "answer": "2026년 2학기 수강신청은 8월 19일부터 8월 23일까지입니다.",
  "context": "수강신청 기간은 매 학기 개강 3주 전 월요일부터 금요일까지 5일간 진행됩니다..."
}
```

### 질문 유형별 프롬프트 전략

| 유형 | 예시 질문 | 생성 전략 |
|------|-----------|-----------|
| 사실형 | "수강신청 기간은 언제예요?" | key_facts 항목 → 질문화 |
| 절차형 | "휴학 신청 방법 알려줘" | 절차 관련 clean_text → 순서 질문 |
| 가정형 | "수강신청 놓치면 어떻게 해요?" | 조건/예외 상황 가정 |
| 비교형 | "수강정정이랑 수강취소 차이가 뭐야?" | 유사 개념 2개 청크 조합 |
| 구어체 | "기숙사 언제 신청해요?" | expected_questions 기반 |

---

## 참고 문헌

- [Self-Instruct (Wang et al., 2023)](https://arxiv.org/abs/2212.10560)
- [SimRAG (arXiv:2410.17952)](https://arxiv.org/pdf/2410.17952)
- [CRAFT (arXiv:2409.02098)](https://arxiv.org/pdf/2409.02098)
- [Multi-Stage Domain-Grounded (arXiv:2509.25736)](https://arxiv.org/pdf/2509.25736)
- [SCoT QA Generation (arXiv:2402.11770)](https://arxiv.org/pdf/2402.11770)
- [DataMorgana (arXiv:2501.12789)](https://arxiv.org/pdf/2501.12789)
- [SYNQA (arXiv:2504.05317)](https://arxiv.org/pdf/2504.05317)
- [HuggingFace RAG Evaluation Cookbook](https://huggingface.co/learn/cookbook/en/rag_evaluation)
- [HuggingFace Private Synthetic Data Blog](https://huggingface.co/blog/daqc/private-synthetic-data-generation)
