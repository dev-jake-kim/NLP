# 충남대 QA 데이터 수집 파이프라인

학교 QA LLM 시스템 구축을 위한 데이터 수집 도구.  
충남대(`*.cnu.ac.kr`) 웹사이트를 크롤링하여 학생 QA용 지식 데이터를 만든다.

---

## 환경 설정

```bash
conda activate NLP
pip install -r requirements.txt
playwright install chromium
conda install -c conda-forge alsa-lib  # Linux 서버 전용 (ALSA 의존성)
```

### 학교 계정 등록 (로그인 크롤링 시 필요)

```bash
# 방법 1: conda 환경변수 (권장 - 영구 저장)
conda env config vars set CNU_ID=학번 CNU_PW=비밀번호 -n NLP
conda activate NLP  # 재활성화 필요

# 방법 2: .env 파일
echo "CNU_ID=학번" >> .env
echo "CNU_PW=비밀번호" >> .env
set -a && source .env && set +a  # 실행 전 적용

# 방법 3: 실행 시 직접 입력
python pipeline.py crawl --login  # 실행하면 프롬프트로 입력
```

---

## 파이프라인 흐름

```
Stage 1: crawl   →  data/raw/        (원본 HTML, PDF, HWP)
Stage 2: parse   →  data/parsed/     (텍스트 추출 JSONL)
Stage 3: enrich  →  data/knowledge/  (LLM 지식 가공 JSONL)
```

각 단계는 독립적으로 실행한다. Stage 1 완료 후 결과를 확인하고 Stage 2를 실행한다.

---

## 사용법

### Stage 1: 크롤링

```bash
# 메인 사이트 BFS 크롤링 (기본 시작: plus.cnu.ac.kr)
python pipeline.py crawl --max-pages 500

# 포털 로그인 포함 (로그인 필요 페이지까지 수집)
python pipeline.py crawl --login --max-pages 500

# 시작 URL 지정 (다른 서브도메인부터 시작)
python pipeline.py crawl --start-url https://dorm.cnu.ac.kr/html/kr/ --max-pages 200

# 특정 URL만 수집 (BFS 없이 해당 URL 1개만)
python pipeline.py crawl --add-url https://cem.cnu.ac.kr
python pipeline.py crawl --add-url https://library.cnu.ac.kr/ https://dorm.cnu.ac.kr/

# 로컬 PDF 파일 추가 (parsed/pdfs.jsonl로 직행)
python pipeline.py crawl --add-pdf ./학칙.pdf ./장학안내.pdf

# 폴더 전체 변환
python pipeline.py crawl --add-pdf data/hwp2pdf/
```

> BFS는 `*.cnu.ac.kr` 전체 서브도메인을 자동으로 따라간다.  
> 이미 수집한 URL은 자동으로 건너뛴다 (재실행 안전).

---

### Stage 2: 파싱

Stage 1 결과(`data/raw/`)를 읽어 텍스트를 추출하고 JSONL로 저장한다.

```bash
python pipeline.py parse
```

**출력 파일:**
| 파일 | 내용 |
|---|---|
| `data/parsed/pages.jsonl` | 일반 웹페이지 |
| `data/parsed/boards.jsonl` | 게시판 게시글 |
| `data/parsed/pdfs.jsonl` | PDF 문서 |

---

### Stage 3: LLM 지식 가공

Stage 2 결과(`data/parsed/`)를 vllm 서버의 EXAONE-Deep-32B로 가공하여 지식 레이어를 만든다.  
텍스트는 청크 단위(최대 1500자)로 분할되어 8개 스레드가 병렬 처리한다.

#### vllm 서버 시작 (별도 터미널)

```bash
bash start_vllm.sh
```

서버가 준비되면 `Application startup complete.` 로그가 출력된다.  
로그 파일: `vllm.log`

#### vllm 서버 종료

```bash
# 방법 1: start_vllm.sh를 실행한 터미널에서
Ctrl+C

# 방법 2: 백그라운드 실행 중일 때
pkill -f "vllm serve"

# 방법 3: 포트로 프로세스 찾아서 종료
kill $(lsof -t -i:8000)
```

종료 시 `[YYYY-MM-DD HH:MM:SS] vllm 서버 종료됨` 로그가 `vllm.log`에 기록된다.

#### enrich 실행

```bash
# 10개만 테스트 (vllm 기본)
python pipeline.py enrich --limit 10

# 전체 처리 (재실행 안전 — 이미 처리한 청크는 건너뜀)
python pipeline.py enrich

# Ollama 백엔드로 전환
python pipeline.py enrich --backend ollama

# 특정 서버/모델 지정
python pipeline.py enrich --ollama-url http://localhost:11434 --model exaone-deep:32b
```

**출력 파일:**
| 파일 | 내용 |
|---|---|
| `data/knowledge/enriched.jsonl` | 주제분류 + 핵심정보 + 예상질문 + QA쌍 (청크 단위) |
| `data/knowledge/errors.log` | 가공 실패 레코드 |

> API 사용법은 [`vllm_api.md`](vllm_api.md) 참고.

---

### 데이터 확인

```bash
# raw 파일 목록 + 샘플 미리보기
python pipeline.py inspect --stage raw

# parsed 레코드 샘플 5개 + 통계
python pipeline.py inspect --stage parsed

# knowledge 레코드 샘플 5개 (Stage 3 결과 확인)
python pipeline.py inspect --stage knowledge

# 전체 수집 현황 요약 (Stage 1/2/3 모두)
python pipeline.py stats
```

---

### 데이터 초기화

오류 발생 또는 처음부터 다시 수집할 때 사용한다.

```bash
# 대화형 메뉴 (권장)
python reset.py

# 전체 삭제
python reset.py --all

# raw 파일만 삭제 (HTML/PDF/HWP)
python reset.py --raw

# parsed JSONL만 삭제 (raw는 유지)
python reset.py --parsed

# -y: 확인 없이 바로 실행
python reset.py --all -y
```

---

## 디렉토리 구조

```
NLP/
├── pipeline.py        # 메인 실행 파일
├── reset.py           # 데이터 초기화
├── start_vllm.sh      # vllm 서버 시작 스크립트
├── requirements.txt
├── pipeline.md        # Mermaid 파이프라인 시각화
├── vllm_api.md        # vllm API 사용 가이드
├── crawler/
│   ├── fetcher.py     # HTTP 요청 (*.cnu.ac.kr 전체 허용)
│   ├── login.py       # Playwright 포털 로그인
│   ├── parser.py      # HTML 본문/표/첨부파일 추출
│   ├── pdf_handler.py # PDF 텍스트 추출 (pdfplumber)
│   └── store.py       # 파일 저장 + 중복 방지
├── enricher/
│   ├── ollama_client.py  # VllmClient / OllamaClient / OllamaPool
│   ├── chunker.py        # 텍스트 청킹 (최대 1500자, 단락 우선)
│   ├── prompts.py        # 한국어 프롬프트 템플릿
│   └── enricher.py       # parsed → knowledge 가공 (ThreadPoolExecutor)
└── data/
    ├── raw/           # 원본 HTML + {hash}.json 메타
    ├── raw_pdf/       # 원본 PDF + {hash}.json 메타
    ├── raw_hwp/       # 원본 HWP (텍스트 미추출, PDF로 변환 후 --add-pdf)
    ├── parsed/        # JSONL 텍스트 데이터
    ├── knowledge/     # Stage 3 LLM 가공 결과
    └── errors.log     # 수집/파싱 오류 기록
```

---

## HWP 파일 처리

HWP 파일은 라이브러리 불안정으로 텍스트 추출을 생략한다.  
`data/raw_hwp/`에 파일만 저장되며, 처리 순서는 다음과 같다.

1. Stage 1 크롤링 → `data/raw_hwp/` 에 저장
2. 해당 HWP 파일을 수동으로 PDF로 변환
3. 변환된 PDF를 추가:
   ```bash
   python pipeline.py crawl --add-pdf ./변환된파일.pdf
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
  "attachments": [{"name": "안내문.pdf", "url": "https://..."}],
  "fetched_at": "2026-05-19T10:30:00",
  "source_type": "page"
}
```

---

## 자주 발생하는 문제

**크롤링이 0개로 끝남**
- 이미 수집한 URL에서 시작하면 캐시에서 링크를 추출해 BFS를 이어간다.
- `python pipeline.py stats`로 현재 수집량 확인.
- 처음부터 다시: `python reset.py --all -y`

**Playwright ALSA 오류 (Linux 서버)**
```bash
conda install -c conda-forge alsa-lib
```
이후 `login.py`가 자동으로 `LD_LIBRARY_PATH`를 설정한다.

**특정 서브도메인이 수집 안 됨**
- `--add-url`로 해당 도메인을 직접 지정해 시작점으로 추가한다.
```bash
python pipeline.py crawl --add-url https://cem.cnu.ac.kr --max-pages 100
```

**vllm 서버에 연결할 수 없음**
- `bash start_vllm.sh` 실행 후 `Application startup complete.` 메시지 확인
- `curl http://localhost:8000/v1/models` 로 서버 상태 확인
- `vllm.log` 에서 오류 내용 확인
