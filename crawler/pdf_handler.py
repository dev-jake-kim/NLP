from datetime import datetime
from pathlib import Path

import pdfplumber


def extract_text_from_pdf(pdf_path: Path) -> tuple[str, int]:
    """pdfplumber로 텍스트와 표를 추출. (text, page_count) 반환."""
    parts = []
    page_count = 0
    with pdfplumber.open(pdf_path) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text:
                parts.append(text)
            # 표도 텍스트로 직렬화
            for table in page.extract_tables() or []:
                for row in table:
                    row_text = " | ".join(cell or "" for cell in row)
                    if row_text.strip():
                        parts.append(row_text)
    return "\n\n".join(parts), page_count


def process_local_pdf(path: str) -> dict | None:
    """로컬 PDF 파일을 Parsed 레코드로 변환."""
    pdf_path = Path(path).resolve()
    if not pdf_path.exists():
        return None

    text, page_count = extract_text_from_pdf(pdf_path)
    return {
        "source": str(pdf_path),
        "source_type": "pdf_local",
        "text": text,
        "page_count": page_count,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
    }


def process_downloaded_pdf(pdf_path: Path, source_url: str) -> dict:
    """다운로드된 PDF를 Parsed 레코드로 변환."""
    text, page_count = extract_text_from_pdf(pdf_path)
    return {
        "source": source_url,
        "source_type": "pdf_web",
        "text": text,
        "page_count": page_count,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
    }
