"""크롤러 유닛 테스트 — 실제 HTTP 요청 없이 Mock 사용."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch, call

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import pipeline
from pipeline import _crawl_bfs
from crawler.fetcher import Fetcher
from crawler.store import Store


def _make_store():
    store = MagicMock(spec=Store)
    store.is_seen.return_value = False
    store.url_hash.side_effect = lambda url: hex(abs(hash(url)))[:16]
    return store


def _make_fetcher(links_per_page: list[str]):
    """호출할 때마다 동일한 링크 목록을 반환하는 Mock Fetcher."""
    fetcher = MagicMock(spec=Fetcher)
    fetcher.get_links.return_value = links_per_page
    return fetcher


# ── Test 1: max_pages 제한 ──────────────────────────────────────────────────

class TestMaxPagesLimit:
    def test_count_does_not_exceed_max_pages(self):
        """_fetch_one 호출 횟수가 max_pages를 초과하지 않아야 한다."""
        max_pages = 5
        fetch_calls: list[str] = []

        def fake_fetch(url, fetcher, store):
            fetch_calls.append(url)
            return True

        links = [f"https://plus.cnu.ac.kr/page/{i}" for i in range(20)]
        fetcher = _make_fetcher(links)
        store = _make_store()

        with patch("pipeline._fetch_one", side_effect=fake_fetch):
            with patch.object(Path, "exists", return_value=True):
                with patch.object(Path, "read_text", return_value="<html></html>"):
                    _crawl_bfs("https://plus.cnu.ac.kr/", max_pages, fetcher, store)

        assert len(fetch_calls) <= max_pages, (
            f"max_pages={max_pages}인데 {len(fetch_calls)}번 fetch됨"
        )

    def test_count_equals_max_pages_when_enough_links(self):
        """링크가 충분하면 정확히 max_pages번 수집해야 한다."""
        max_pages = 3
        fetch_calls: list[str] = []

        def fake_fetch(url, fetcher, store):
            fetch_calls.append(url)
            return True

        links = [f"https://plus.cnu.ac.kr/page/{i}" for i in range(100)]
        fetcher = _make_fetcher(links)
        store = _make_store()

        with patch("pipeline._fetch_one", side_effect=fake_fetch):
            with patch.object(Path, "exists", return_value=True):
                with patch.object(Path, "read_text", return_value="<html></html>"):
                    _crawl_bfs("https://plus.cnu.ac.kr/", max_pages, fetcher, store)

        assert len(fetch_calls) == max_pages, (
            f"max_pages={max_pages}인데 {len(fetch_calls)}번 fetch됨"
        )


# ── Test 2: URL 격리 ────────────────────────────────────────────────────────

class TestUrlIsolation:
    def test_blocked_prefix_urls_not_fetched(self):
        """blocked_prefixes에 속하는 URL은 _fetch_one으로 전달되면 안 된다."""
        fetched_urls: list[str] = []

        def fake_fetch(url, fetcher, store):
            fetched_urls.append(url)
            return True

        # A 타겟에서 시작, B 타겟 링크가 섞여서 반환됨
        links = [
            "https://a.cnu.ac.kr/page/1",
            "https://a.cnu.ac.kr/page/2",
            "https://b.cnu.ac.kr/page/1",   # ← 차단되어야 함
            "https://b.cnu.ac.kr/page/2",   # ← 차단되어야 함
            "https://a.cnu.ac.kr/page/3",
        ]
        fetcher = _make_fetcher(links)
        store = _make_store()
        blocked = frozenset({"https://b.cnu.ac.kr/"})

        with patch("pipeline._fetch_one", side_effect=fake_fetch):
            with patch.object(Path, "exists", return_value=True):
                with patch.object(Path, "read_text", return_value="<html></html>"):
                    _crawl_bfs(
                        "https://a.cnu.ac.kr/",
                        max_pages=20,
                        fetcher=fetcher,
                        store=store,
                        blocked_prefixes=blocked,
                    )

        assert len(fetched_urls) > 1, "링크가 큐에 들어가지 않음 — 테스트 설정 오류"
        for url in fetched_urls:
            assert not url.startswith("https://b.cnu.ac.kr/"), (
                f"차단된 URL이 fetch됨: {url}"
            )

    def test_non_blocked_urls_are_fetched(self):
        """blocked_prefixes에 없는 URL은 정상적으로 fetch되어야 한다."""
        fetched_urls: list[str] = []

        def fake_fetch(url, fetcher, store):
            fetched_urls.append(url)
            return True

        links = [
            "https://a.cnu.ac.kr/page/1",
            "https://a.cnu.ac.kr/page/2",
        ]
        fetcher = _make_fetcher(links)
        store = _make_store()
        blocked = frozenset({"https://b.cnu.ac.kr/"})

        with patch("pipeline._fetch_one", side_effect=fake_fetch):
            with patch.object(Path, "exists", return_value=True):
                with patch.object(Path, "read_text", return_value="<html></html>"):
                    _crawl_bfs(
                        "https://a.cnu.ac.kr/",
                        max_pages=10,
                        fetcher=fetcher,
                        store=store,
                        blocked_prefixes=blocked,
                    )

        a_urls = [u for u in fetched_urls if u.startswith("https://a.cnu.ac.kr/")]
        assert len(a_urls) > 0, "a.cnu.ac.kr URL이 하나도 fetch되지 않음"
