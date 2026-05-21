import os
import sys
import requests
from playwright.sync_api import sync_playwright

PORTAL_URL = "https://portal.cnu.ac.kr/"


def _patch_ld_library_path():
    """conda 환경의 libasound를 우선 로드하도록 LD_LIBRARY_PATH 설정."""
    conda_prefix = os.path.dirname(os.path.dirname(sys.executable))
    lib_path = os.path.join(conda_prefix, "lib")
    existing = os.environ.get("LD_LIBRARY_PATH", "")
    if lib_path not in existing:
        os.environ["LD_LIBRARY_PATH"] = f"{lib_path}:{existing}" if existing else lib_path


def login_portal(username: str, password: str) -> requests.Session:
    """
    Playwright로 충남대 포털 로그인.
    로그인 완료 후 쿠키를 requests.Session으로 변환해 반환.
    반환된 session을 Fetcher에 전달하면 로그인 상태로 크롤링 가능.
    """
    _patch_ld_library_path()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.goto(PORTAL_URL, timeout=60000, wait_until="domcontentloaded")

        page.fill("input[name='user_id']", username)
        page.fill("input[name='user_password']", password)
        page.click("button.login_btn")
        page.wait_for_load_state("networkidle", timeout=30000)

        # 쿠키 → requests.Session
        cookies = context.cookies()
        browser.close()

    session = requests.Session()
    session.headers["User-Agent"] = "CNU-QA-Crawler/1.0 (Educational Project)"
    for c in cookies:
        session.cookies.set(c["name"], c["value"], domain=c.get("domain", ""))

    return session
