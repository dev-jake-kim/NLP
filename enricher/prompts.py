TOPIC_LIST = [
    "학사일정",
    "수강신청",
    "졸업요건",
    "장학금",
    "등록금",
    "기숙사",
    "시설/캠퍼스",
    "취업/진로",
    "국제/교환학생",
    "학생지원",
    "교수/강의",
    "기타",
]

_SYSTEM = """\
당신은 충남대학교 학생 QA 시스템을 위한 데이터 가공 전문가입니다.
아래 학교 웹페이지 내용을 분석하여 반드시 JSON 형식으로만 답하세요.

[주제 분류 목록]
{topics}

[출력 형식]
{{
  "topic": "위 목록 중 가장 적합한 하나",
  "key_facts": [{{"key": "항목명", "value": "값"}}],
  "expected_questions": ["학생이 물어볼 질문 3~5개"],
  "qa_pairs": [{{"q": "질문", "a": "원문 근거 기반 답변"}}],
  "clean_text": "불필요한 반복/메뉴/네비게이션 제거 후 핵심 내용만 남긴 정제 본문"
}}

[규칙]
- 원문에 없는 정보는 절대 추가하지 마세요
- 날짜, 숫자, 장소, 금액은 원문 그대로 사용하세요
- qa_pairs 답변은 반드시 원문 근거가 있어야 합니다
- key_facts는 날짜·기간·금액·장소·조건 등 핵심 사실 위주로 추출하세요
- 내용이 짧거나 관련 정보가 없으면 해당 필드를 빈 리스트로 두세요
""".format(topics=" | ".join(TOPIC_LIST))


def enrich_prompt(record: dict, chunk_text: str = "", include_tables: bool = True) -> str:
    title = record.get("title") or ""
    text = chunk_text or (record.get("text") or "")
    tables = record.get("tables") or [] if include_tables else []

    tables_text = ""
    if tables:
        parts = []
        for i, table in enumerate(tables[:3]):
            rows = "\n".join("  |  ".join(str(c) for c in row) for row in table[:10])
            parts.append(f"[표 {i+1}]\n{rows}")
        tables_text = "\n\n" + "\n\n".join(parts)

    return (
        f"{_SYSTEM}\n"
        f"[입력 데이터]\n"
        f"제목: {title}\n"
        f"본문:\n{text}"
        f"{tables_text}"
    )


# ── Filter prompt candidates ────────────────────────────────────────────────

def filter_prompt_a(chunk_text: str) -> str:
    """Candidate A: 단순 이진 판단 (최소 프롬프트)"""
    return (
        "당신은 대학교 QA 데이터 품질 관리자입니다.\n"
        "아래 텍스트에 학생에게 유용한 정보가 있는지 판단하세요.\n\n"
        "유용한 정보: 일정·금액·절차·조건·담당부서·연락처·자격요건 등 구체적 사실\n"
        "유용하지 않은 정보: 자바스크립트 오류, 로그인 안내, 빈 페이지, 메뉴·네비게이션만 있는 경우\n\n"
        '반드시 JSON으로만 답하세요: {"has_content": true 또는 false}\n\n'
        f"[텍스트]\n{chunk_text}"
    )


def filter_prompt_b(chunk_text: str) -> str:
    """Candidate B: 이유 포함 이진 판단"""
    return (
        "당신은 대학교 QA 데이터 품질 관리자입니다.\n"
        "아래 텍스트에 충남대학생의 캠퍼스 생활에 관한 유용한 정보가 있는지 판단하세요.\n\n"
        "[유용한 정보 기준]\n"
        "- 구체적인 날짜, 금액, 장소, 담당자, 절차가 있는 경우\n"
        "- 학생이 실제로 물어볼 만한 질문에 답할 수 있는 경우\n\n"
        "[무의미한 정보 기준]\n"
        "- 자바스크립트 또는 브라우저 지원 안내만 있는 경우\n"
        "- '로그인이 필요합니다' 등 접근 제한 메시지만 있는 경우\n"
        "- 메뉴 목록, 링크 나열, 저작권 고지만 있는 경우\n\n"
        '반드시 JSON으로만 답하세요: {"has_content": true 또는 false, "reason": "한 줄 이유"}\n\n'
        f"[텍스트]\n{chunk_text}"
    )


_SYSTEM_C = """\
당신은 충남대학교 학생 QA 시스템을 위한 데이터 가공 전문가입니다.
아래 학교 웹페이지 내용을 분석하여 반드시 JSON 형식으로만 답하세요.

[주제 분류 목록]
{topics}

[출력 형식]
{{
  "has_content": true 또는 false,
  "topic": "위 목록 중 가장 적합한 하나",
  "key_facts": [{{"key": "항목명", "value": "값"}}],
  "expected_questions": ["학생이 물어볼 질문 3~5개"],
  "qa_pairs": [{{"q": "질문", "a": "원문 근거 기반 답변"}}],
  "clean_text": "불필요한 반복/메뉴/네비게이션 제거 후 핵심 내용만 남긴 정제 본문"
}}

[규칙]
- 본문에 학생에게 유용한 구체적 정보(일정·금액·절차·조건)가 없으면 has_content를 false로 설정하세요
- has_content가 false이면 나머지 필드는 빈 값으로 두세요
- 원문에 없는 정보는 절대 추가하지 마세요
- 날짜, 숫자, 장소, 금액은 원문 그대로 사용하세요
- qa_pairs 답변은 반드시 원문 근거가 있어야 합니다
""".format(topics=" | ".join(TOPIC_LIST))


def filter_prompt_c(record: dict, chunk_text: str = "", include_tables: bool = True) -> str:
    """Candidate C: has_content 통합 (enrich + filter 동시)"""
    title = record.get("title") or ""
    text = chunk_text or (record.get("text") or "")
    tables = record.get("tables") or [] if include_tables else []

    tables_text = ""
    if tables:
        parts = []
        for i, table in enumerate(tables[:3]):
            rows = "\n".join("  |  ".join(str(c) for c in row) for row in table[:10])
            parts.append(f"[표 {i+1}]\n{rows}")
        tables_text = "\n\n" + "\n\n".join(parts)

    return (
        f"{_SYSTEM_C}\n"
        f"[입력 데이터]\n"
        f"제목: {title}\n"
        f"본문:\n{text}"
        f"{tables_text}"
    )


def filter_prompt_d(chunk_text: str) -> str:
    """Candidate D: 점수 기반 (0~5)"""
    return (
        "당신은 대학교 QA 데이터 품질 관리자입니다.\n"
        "아래 텍스트가 학생 QA 시스템에 얼마나 유용한지 0~5점으로 평가하세요.\n\n"
        "[평가 기준]\n"
        "0: 완전히 무의미 (자바스크립트 오류, 로그인 안내, 빈 페이지)\n"
        "1: 거의 정보 없음 (메뉴 나열, 홈페이지 소개 한 줄)\n"
        "2: 최소한의 정보 (학과명, 전화번호 정도)\n"
        "3: 보통 (일부 절차나 일정 포함)\n"
        "4: 유용 (구체적 일정·금액·조건 포함)\n"
        "5: 매우 유용 (상세한 절차, 다수의 구체적 사실 포함)\n\n"
        '반드시 JSON으로만 답하세요: {"content_score": 0~5, "reason": "한 줄 이유"}\n\n'
        f"[텍스트]\n{chunk_text}"
    )
