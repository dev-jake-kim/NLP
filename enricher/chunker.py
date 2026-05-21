"""
현재 청킹 전략:
  - PDF (pdf_local / pdf_web): 페이지 단위 (\n\n 기준 분할, pdf_handler가 페이지별로 이어붙임)
  - 웹페이지 / 게시글 (page / board): 단락 단위 (\n\n 기준 분할)
  두 경우 모두 min_chars 미만이면 다음 조각과 합치고, max_chars 초과하면 강제 분할.

TODO: 재귀 분할(recursive splitting)로 교체
  단락(\n\n) → 문장(。?!) → 고정 크기 순으로 시도해 의미 단위를 최대한 보존.
"""

_MAX_CHARS = 1500
_MIN_CHARS = 200


def chunk_text(text: str, max_chars: int = _MAX_CHARS, min_chars: int = _MIN_CHARS) -> list[str]:
    if not text or not text.strip():
        return [""]

    parts = [p.strip() for p in text.split("\n\n") if p.strip()]

    # 짧은 조각은 다음과 합침
    merged: list[str] = []
    buf = ""
    for part in parts:
        if not buf:
            buf = part
        elif len(buf) < min_chars or len(buf) + len(part) + 2 <= max_chars:
            buf = buf + "\n\n" + part
        else:
            merged.append(buf)
            buf = part
    if buf:
        merged.append(buf)

    # max_chars 초과 조각은 강제 분할
    result: list[str] = []
    for chunk in merged:
        while len(chunk) > max_chars:
            result.append(chunk[:max_chars])
            chunk = chunk[max_chars:]
        if chunk:
            result.append(chunk)

    return result if result else [""]
