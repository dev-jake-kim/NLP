import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from readability import Document


def parse_html(url: str, html: str) -> dict:
    """HTML → Parsed 레코드. 게시판 URL이면 parse_board() 결과를 포함."""
    fetched_at = datetime.now().isoformat(timespec="seconds")

    soup = BeautifulSoup(html, "lxml")
    title = _get_title(soup)

    # 게시판 단일 게시글 페이지
    if re.search(r"/_prog/_board/.*mode=V", url):
        board = _parse_board_post(soup, url)
        return {
            "url": url,
            "title": board.get("title") or title,
            "text": board.get("text", ""),
            "tables": board.get("tables", []),
            "attachments": board.get("attachments", []),
            "date": board.get("date", ""),
            "fetched_at": fetched_at,
            "source_type": "board",
        }

    # 일반 페이지
    try:
        doc = Document(html)
        content_html = doc.summary()
        content_soup = BeautifulSoup(content_html, "lxml")
        text = _clean_text(content_soup.get_text(separator="\n"))
    except Exception:
        text = _clean_text(soup.get_text(separator="\n"))

    tables = _extract_tables(soup)
    attachments = _extract_attachments(soup, url)

    return {
        "url": url,
        "title": title,
        "text": text,
        "tables": tables,
        "attachments": attachments,
        "fetched_at": fetched_at,
        "source_type": "page",
    }


def parse_board_list(url: str, html: str) -> list[str]:
    """게시판 목록 페이지에서 게시글 상세 URL 목록 반환."""
    soup = BeautifulSoup(html, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "mode=V" in href or re.search(r"_board.*no=\d+", href):
            full = urljoin(url, href)
            links.append(full)
    return list(dict.fromkeys(links))


def _parse_board_post(soup: BeautifulSoup, base_url: str) -> dict:
    title = _get_title(soup)
    date = ""

    # 날짜 패턴 추출
    date_tag = soup.find(string=re.compile(r"\d{4}[-./]\d{2}[-./]\d{2}"))
    if date_tag:
        m = re.search(r"\d{4}[-./]\d{2}[-./]\d{2}", str(date_tag))
        if m:
            date = m.group()

    # 본문 영역 추정
    body_candidates = soup.select(".board_view, .view_content, #content, .content, article, .post-content")
    if body_candidates:
        content_el = body_candidates[0]
    else:
        content_el = soup.body or soup

    text = _clean_text(content_el.get_text(separator="\n"))
    tables = _extract_tables(BeautifulSoup(str(content_el), "lxml"))
    attachments = _extract_attachments(soup, base_url)

    return {"title": title, "text": text, "tables": tables, "attachments": attachments, "date": date}


def _get_title(soup: BeautifulSoup) -> str:
    tag = soup.find("title")
    if tag:
        return _clean_text(tag.get_text()).split("|")[0].split("-")[0].strip()
    h1 = soup.find("h1")
    return _clean_text(h1.get_text()) if h1 else ""


def _extract_tables(soup: BeautifulSoup) -> list[list[list[str]]]:
    tables = []
    for table in soup.find_all("table"):
        rows = []
        for tr in table.find_all("tr"):
            cells = [_clean_text(td.get_text()) for td in tr.find_all(["td", "th"])]
            if any(cells):
                rows.append(cells)
        if rows:
            tables.append(rows)
    return tables


def _extract_attachments(soup: BeautifulSoup, base_url: str) -> list[dict]:
    attachments = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        name = _clean_text(a.get_text()) or href.split("/")[-1]
        if any(ext in href.lower() for ext in (".pdf", ".hwp", ".hwpx", ".xlsx", ".docx")):
            attachments.append({"name": name, "url": urljoin(base_url, href)})
        elif "download" in href.lower() or "file" in href.lower():
            attachments.append({"name": name, "url": urljoin(base_url, href)})
    return attachments


def _clean_text(text: str) -> str:
    text = re.sub(r"\r\n|\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
