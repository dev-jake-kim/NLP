# 데이터 수집 파이프라인

## 전체 흐름

```mermaid
flowchart TD
    A["수집 대상 정의\n학사 / 수강 / 장학 / 기숙사 / 도서관 ..."] --> B

    B["Fetcher\nrobots.txt 검사 + GET\n(delay 1.5s)"]

    C["추가 URL 입력\npipeline.py crawl --add-url"] --> B
    D["로컬 PDF 입력\npipeline.py crawl --add-pdf"] --> E

    B --> F{콘텐츠 타입}

    F -->|HTML 정적 페이지\n/html/kr/| G["Parser\nreadability 본문 추출\n표 직렬화"]
    F -->|게시판 게시글\n/_prog/_board/?mode=V| H["Board Parser\n게시글 본문 + 첨부파일"]
    F -->|PDF 첨부파일| E["PDF Handler\npdfplumber 텍스트 추출"]
    F -->|HWP 첨부파일| I["HWP 저장만\n(텍스트 미추출)\n→ PDF 변환 후 --add-pdf"]

    G --> J[("Raw Layer\ndata/raw/*.html")]
    H --> J
    E --> K[("Raw PDF\ndata/raw_pdf/*.pdf")]
    I --> L[("Raw HWP\ndata/raw_hwp/*.hwp")]

    J -->|pipeline.py parse| M["Store\n중복 검사 + JSONL 저장"]
    K -->|pipeline.py parse| M

    M --> N[("Parsed Layer\ndata/parsed/\n  pages.jsonl\n  boards.jsonl\n  pdfs.jsonl")]

    N -->|pipeline.py enrich| O["Chunker\n단락 단위 분할\n최대 1500자"]
    O --> P["ThreadPoolExecutor\n8 workers\n병렬 HTTP 요청"]
    P --> Q["vllm 서버\nEXAONE-Deep-32B\ncontinuous batching"]
    Q --> R[("Knowledge Layer\ndata/knowledge/\n  enriched.jsonl")]
    R -->|다음 단계| S["RAG 인덱싱\n(ChromaDB / FAISS)"]
```

---

## 명령어 참조

| 명령 | 설명 |
|---|---|
| `bash start_vllm.sh` | vllm 서버 시작 (별도 터미널) |
| `pkill -f "vllm serve"` | vllm 서버 종료 |
| `python pipeline.py crawl` | 메인 사이트 BFS 크롤링 (raw/ 저장) |
| `python pipeline.py crawl --add-url <URL>` | 특정 URL만 수집 |
| `python pipeline.py crawl --add-pdf <파일>` | 로컬 PDF 추가 (parsed/ 직행) |
| `python pipeline.py crawl --login` | 포털 로그인 후 크롤링 |
| `python pipeline.py parse` | raw/ → parsed/ JSONL 변환 |
| `python pipeline.py enrich` | parsed/ → knowledge/ LLM 가공 (vllm 기본) |
| `python pipeline.py enrich --backend ollama` | Ollama 백엔드로 실행 |
| `python pipeline.py enrich --limit 10` | 10개 청크만 처리 (테스트용) |
| `python pipeline.py inspect --stage raw` | raw 파일 목록 + 샘플 미리보기 |
| `python pipeline.py inspect --stage parsed` | parsed 레코드 샘플 5개 |
| `python pipeline.py inspect --stage knowledge` | knowledge 레코드 샘플 5개 |
| `python pipeline.py stats` | 전체 현황 테이블 출력 |

---

## 데이터 계층

```
data/
├── raw/           # Stage 1 출력: 원본 HTML
├── raw_pdf/       # Stage 1 출력: 원본 PDF
├── raw_hwp/       # Stage 1 출력: 원본 HWP (텍스트 미추출)
├── parsed/        # Stage 2 출력
│   ├── pages.jsonl    # 일반 웹페이지
│   ├── boards.jsonl   # 게시판 게시글
│   └── pdfs.jsonl     # PDF 문서
├── knowledge/     # Stage 3 출력
│   ├── enriched.jsonl # LLM 가공 결과 (청크 단위)
│   └── errors.log     # 가공 실패 기록
└── errors.log     # 수집/파싱 오류 기록
```

---

## Parsed 레코드 형식

```json
{
  "url_hash": "3f8a1b2c4d5e6f7a",
  "url": "https://plus.cnu.ac.kr/html/kr/sub01/...",
  "title": "수강신청 안내",
  "text": "수강신청 기간은 ...",
  "tables": [["항목", "내용"], ["기간", "08.19~08.23"]],
  "attachments": [{"name": "안내문.pdf", "url": "/_prog/file/download?id=..."}],
  "fetched_at": "2026-05-19T10:30:00",
  "source_type": "page"
}
```

---

## Knowledge 레코드 형식 (Stage 3 출력)

레코드 하나는 원본 문서의 청크 하나에 대응한다 (`chunk_index` / `chunk_total`로 추적).

```json
{
  "url_hash": "3f8a1b2c4d5e6f7a",
  "url": "https://plus.cnu.ac.kr/html/kr/sub01/...",
  "title": "수강신청 안내",
  "source_type": "page",
  "fetched_at": "2026-05-19T10:30:00",
  "chunk_index": 0,
  "chunk_total": 3,
  "topic": "수강신청",
  "key_facts": [
    {"key": "신청기간", "value": "2026-08-19~08-23"},
    {"key": "신청방법", "value": "충남대 학사포털 → 수강신청"}
  ],
  "expected_questions": [
    "수강신청은 언제 해요?",
    "수강신청 방법 알려줘",
    "수강신청 기간 지나면 어떻게 해?"
  ],
  "qa_pairs": [
    {
      "q": "2026년 2학기 수강신청 기간이 언제야?",
      "a": "2026년 2학기 수강신청은 8월 19일부터 8월 23일까지입니다."
    }
  ],
  "clean_text": "수강신청 안내 ...",
  "enriched_at": "2026-05-19T11:00:00"
}
```
