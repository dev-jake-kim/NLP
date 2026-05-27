"""
각 학과 서브도메인 홈페이지를 방문해 공지사항/게시판 링크를 자동 발견하는 스크립트.
발견된 URL을 검증(HEAD 200)하고 결과를 출력한다.
"""
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "CNU-QA-Crawler/1.0 (Educational Project)"}
TIMEOUT = 10

# 공지사항/게시판 키워드 (URL 경로에 포함된 경우)
NOTICE_KEYWORDS = [
    "notice", "board", "community", "bulletin", "announcement",
    "news", "job", "career", "employment", "scholarship",
    "form", "data", "seminar", "event", "calendar",
    "recruit", "grad", "master", "bachelor",
    "공지", "게시", "소식", "자료",
]

# 제외할 패턴
EXCLUDE_PATTERNS = [
    r"mode=calendar",
    r"srSearchVal=",
    r"#",
    r"javascript:",
    r"mailto:",
    r"\.pdf$",
    r"\.hwp$",
    r"\.zip$",
    r"login",
    r"logout",
    r"mypage",
    r"map\.do",
]

# 이미 targets.py에 있는 도메인별 공지 URL (중복 방지용)
EXISTING_NOTICE_URLS = set()

# 탐색할 학과 서브도메인 목록 (name, homepage_url)
DEPT_HOMEPAGES = [
    # 인문대학
    ("국어국문학과", "http://korean.cnu.ac.kr/"),
    ("영어영문학과", "https://english.cnu.ac.kr/english/index.do"),
    ("독어독문학과", "https://german.cnu.ac.kr/german/index.do"),
    ("불어불문학과", "https://french.cnu.ac.kr/french/index.do"),
    ("사학과", "https://history.cnu.ac.kr/history/index.do"),
    ("국사학과", "https://koreanhistory.cnu.ac.kr/koreanhistory/index.do"),
    ("철학과", "https://philosophy.cnu.ac.kr/phil/index.do"),
    ("언어학과", "https://linguistics.cnu.ac.kr/"),
    # 사회과학대학
    ("사회학과", "https://soc.cnu.ac.kr/"),
    ("문헌정보학과", "https://lis.cnu.ac.kr/lis/index.do"),
    ("심리학과", "https://psychology.cnu.ac.kr/cnupsy/index.do"),
    ("언론정보학과", "https://comm.cnu.ac.kr/comm/index.do"),
    ("사회복지학과", "https://welfare.cnu.ac.kr/welfare/index.do"),
    ("행정학부", "https://cnupa.cnu.ac.kr/pa/index.do"),
    ("정치외교학과", "https://politics.cnu.ac.kr/politics/index.do"),
    ("도시자치융합학과", "https://autonomy.cnu.ac.kr/autonomy/index.do"),
    # 자연과학대학
    ("수학과", "http://math.cnu.ac.kr/"),
    ("정보통계학과", "http://stat.cnu.ac.kr/"),
    ("물리학과", "http://physics.cnu.ac.kr/"),
    ("천문우주과학과", "http://astro1.cnu.ac.kr/"),
    ("화학과", "http://chem.cnu.ac.kr/"),
    ("생화학과", "http://biochemistry.cnu.ac.kr/"),
    ("지질환경과학과", "https://geo.cnu.ac.kr/"),
    ("해양환경과학과", "https://ocean.cnu.ac.kr/"),
    ("스포츠과학과", "http://sports.cnu.ac.kr/"),
    ("무용학과", "http://dance.cnu.ac.kr/"),
    # 경상대학
    ("경제학과", "https://economics.cnu.ac.kr/"),
    ("경영학부", "https://biz.cnu.ac.kr/"),
    ("무역학과", "https://trade.cnu.ac.kr/"),
    ("아시아비즈니스국제학과", "https://abis.cnu.ac.kr/"),
    # 공과대학
    ("건축학과", "http://archi.cnu.ac.kr/"),
    ("건축공학과", "http://archi-eng.cnu.ac.kr/"),
    ("토목공학과", "http://civileng.cnu.ac.kr/"),
    ("환경공학과", "http://envi.cnu.ac.kr/"),
    ("기계공학부", "http://me.cnu.ac.kr/"),
    ("메카트로닉스공학과", "http://mec.cnu.ac.kr/"),
    ("선박해양공학과", "http://ship.cnu.ac.kr/"),
    ("항공우주공학과", "http://aero.cnu.ac.kr/"),
    ("신소재공학과", "http://mse.cnu.ac.kr/"),
    ("유기재료공학과", "http://omeng.cnu.ac.kr/"),
    ("응용화학공학과", "https://ceac.cnu.ac.kr/"),
    ("전기공학과", "http://elec.cnu.ac.kr/"),
    ("전자공학과", "http://ee.cnu.ac.kr/"),
    ("전파정보통신공학과", "https://rice.cnu.ac.kr/rice/index.do"),
    ("에너지공학과", "https://energy.cnu.ac.kr/"),
    ("자율운항시스템공학과", "https://avse.cnu.ac.kr/avse1/index.do"),
    # 컴퓨터인공지능학부 - computer.cnu.ac.kr (이미 알려진 서브도메인)
    ("컴퓨터인공지능학부", "https://computer.cnu.ac.kr/computer/index.do"),
    # 농업생명과학대학
    ("식물자원학과", "https://crop.cnu.ac.kr/"),
    ("원예학과", "https://horti.cnu.ac.kr/"),
    ("산림환경자원학과", "https://forestry.cnu.ac.kr/"),
    ("환경소재공학과", "https://wood.cnu.ac.kr/"),
    ("동물자원생명과학과", "https://animal.cnu.ac.kr/"),
    ("동물바이오시스템과학과", "https://asbt.cnu.ac.kr/"),
    ("응용생물학과", "https://abio.cnu.ac.kr/"),
    ("생물환경화학과", "https://bec.cnu.ac.kr/"),
    ("식품공학과", "http://fst.cnu.ac.kr/"),
    ("지역환경토목학과", "https://are.cnu.ac.kr/"),
    ("스마트농업시스템기계공학과", "https://bme.cnu.ac.kr/"),
    ("농업경제학과", "https://agrieco.cnu.ac.kr/"),
    # 사범대학
    ("국어교육과", "http://koreanedu.cnu.ac.kr/"),
    ("영어교육과", "http://enedu.cnu.ac.kr/"),
    ("교육학과", "http://education.cnu.ac.kr/"),
    ("체육교육과", "http://sportsedu.cnu.ac.kr/"),
    ("수학교육과", "https://mathedu.cnu.ac.kr/"),
    ("기술교육과", "http://techedu.cnu.ac.kr/"),
    ("건설공학교육과", "https://conedu.cnu.ac.kr/"),
    ("기계공학교육과", "https://mmee.cnu.ac.kr/"),
    ("전기전자통신공학교육과", "https://eedu.cnu.ac.kr/"),
    ("화학공학교육과", "http://cnucee.cnu.ac.kr/"),
]

session = requests.Session()
session.headers.update(HEADERS)


def is_notice_url(url: str) -> bool:
    path = urlparse(url).path.lower()
    query = urlparse(url).query.lower()
    # 제외 패턴 먼저 확인
    for pat in EXCLUDE_PATTERNS:
        if re.search(pat, url, re.IGNORECASE):
            return False
    # .do로 끝나는 경로만 허용
    if not path.endswith(".do"):
        return False
    # 공지 키워드 포함 여부
    return any(kw in path or kw in query for kw in NOTICE_KEYWORDS)


def fetch_html(url: str) -> str | None:
    try:
        resp = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        if resp.status_code == 200:
            # 인코딩 처리
            if resp.encoding and resp.encoding.lower() in ("utf-8", "utf8"):
                return resp.text
            import chardet
            enc = chardet.detect(resp.content)["encoding"] or "utf-8"
            return resp.content.decode(enc, errors="replace")
    except Exception:
        pass
    return None


def head_ok(url: str) -> bool:
    try:
        resp = session.head(url, timeout=TIMEOUT, allow_redirects=True)
        return resp.status_code in (200, 301, 302)
    except Exception:
        return False


def discover_dept_notices(name: str, homepage: str) -> list[dict]:
    html = fetch_html(homepage)
    if not html:
        return []

    base = homepage
    soup = BeautifulSoup(html, "html.parser")

    # 네비게이션 영역 우선 탐색 (nav, ul.lnb, ul.snb, #gnb, #lnb 등)
    nav_candidates = (
        soup.find_all("nav")
        + soup.find_all(class_=re.compile(r"(lnb|snb|gnb|nav|menu|sidebar)", re.I))
        + soup.find_all(id=re.compile(r"(lnb|snb|gnb|nav|menu|sidebar)", re.I))
    )

    all_links: set[str] = set()

    # 네비에서 먼저 수집
    for nav in nav_candidates:
        for a in nav.find_all("a", href=True):
            href = a["href"].strip()
            full = urljoin(base, href)
            if is_notice_url(full):
                all_links.add(full)

    # 네비에서 못 찾으면 전체 페이지 스캔
    if not all_links:
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            full = urljoin(base, href)
            if is_notice_url(full):
                all_links.add(full)

    # 도메인 필터: 반드시 같은 서브도메인이어야
    base_netloc = urlparse(base).netloc
    filtered = [u for u in all_links if urlparse(u).netloc == base_netloc]

    # HEAD 검증
    verified = []
    for url in sorted(filtered):
        if head_ok(url):
            verified.append({"dept": name, "url": url})
            time.sleep(0.2)

    return verified


def main():
    results: dict[str, list[str]] = {}  # dept -> [url, ...]

    with ThreadPoolExecutor(max_workers=8) as exe:
        futures = {
            exe.submit(discover_dept_notices, name, url): name
            for name, url in DEPT_HOMEPAGES
        }
        for fut in as_completed(futures):
            dept = futures[fut]
            try:
                found = fut.result()
                if found:
                    results[dept] = [e["url"] for e in found]
                    print(f"[OK] {dept}: {len(found)}개")
                    for e in found:
                        print(f"     {e['url']}")
                else:
                    print(f"[--] {dept}: 없음")
            except Exception as e:
                print(f"[ERR] {dept}: {e}")

    # targets.py 추가용 코드 출력
    print("\n\n# ── 신규 발견된 학과 공지 (targets.py 추가용) ─────────────────────")
    for dept, urls in sorted(results.items()):
        for url in urls:
            # 간단한 이름 생성
            path = urlparse(url).path.rstrip("/")
            slug = path.rsplit("/", 1)[-1].replace(".do", "")
            entry_name = f"{dept}_{slug}"
            print(f'    {{"name": "{entry_name}", "url": "{url}", "max_pages": DEPARTMENT_MAX_PAGES}},')


if __name__ == "__main__":
    main()
