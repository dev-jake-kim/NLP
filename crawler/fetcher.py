import time
import urllib.robotparser
from urllib.parse import urljoin, urlparse

import chardet
import requests
from bs4 import BeautifulSoup

# 크롤링 허용 도메인 (*.cnu.ac.kr 전체)
ALLOWED_SUFFIX = ".cnu.ac.kr"

# 로그인 없이 수집 불가한 도메인 (로그인 세션 없으면 건너뜀)
LOGIN_REQUIRED_DOMAINS = {
    "portal.cnu.ac.kr",
    "with.cnu.ac.kr",
}


class Fetcher:
    USER_AGENT = "CNU-QA-Crawler/1.0 (Educational Project)"

    def __init__(
        self,
        base_url: str,
        delay: float = 1.5,
        session: requests.Session = None,
    ):
        self.base_url = base_url
        self.delay = delay
        self.session = session or requests.Session()
        self.session.headers["User-Agent"] = self.USER_AGENT
        self._robots_cache: dict[str, urllib.robotparser.RobotFileParser] = {}
        self._load_robots(base_url)

    def _load_robots(self, url: str):
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin in self._robots_cache:
            return
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(f"{origin}/robots.txt")
        try:
            rp.read()
        except Exception:
            pass
        self._robots_cache[origin] = rp

    def _is_allowed_domain(self, url: str) -> bool:
        netloc = urlparse(url).netloc
        return netloc.endswith(ALLOWED_SUFFIX) or netloc == ALLOWED_SUFFIX.lstrip(".")

    def can_fetch(self, url: str) -> bool:
        # *.cnu.ac.kr 전체는 임시계정 기반 교육용 크롤링이므로 robots.txt 무관하게 허용
        return self._is_allowed_domain(url)

    def get(self, url: str, timeout: int = 15) -> requests.Response | None:
        netloc = urlparse(url).netloc
        # 로그인 세션 없이 로그인 필요 도메인 접근 차단
        if netloc in LOGIN_REQUIRED_DOMAINS and not self._has_session_cookies():
            return None
        if not self.can_fetch(url):
            return None
        time.sleep(self.delay)
        try:
            resp = self.session.get(url, timeout=timeout, allow_redirects=True)
            resp.raise_for_status()
            # 인코딩 자동 감지 (EUC-KR 대응)
            if resp.encoding and resp.encoding.lower() in ("iso-8859-1", "windows-1252"):
                detected = chardet.detect(resp.content)
                if detected["encoding"]:
                    resp.encoding = detected["encoding"]
            return resp
        except Exception:
            return None

    def _has_session_cookies(self) -> bool:
        return len(self.session.cookies) > 0

    def get_html(self, url: str) -> str | None:
        resp = self.get(url)
        if resp is None:
            return None
        ct = resp.headers.get("Content-Type", "")
        if "html" not in ct:
            return None
        return resp.text

    def get_binary(self, url: str) -> tuple[bytes, str] | None:
        """Returns (content, content_type) for non-HTML resources."""
        resp = self.get(url)
        if resp is None:
            return None
        ct = resp.headers.get("Content-Type", "")
        return resp.content, ct

    def get_links(self, base_url: str, html: str) -> list[str]:
        soup = BeautifulSoup(html, "lxml")
        links = []
        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue
            full = urljoin(base_url, href)
            # *.cnu.ac.kr 전체 허용
            if self._is_allowed_domain(full):
                links.append(full.split("#")[0])  # 앵커 제거
        return list(dict.fromkeys(links))  # 순서 유지 중복 제거
