#!/usr/bin/env python3
"""
충남대 QA 데이터 수집 파이프라인

사용법:
  python pipeline.py crawl                          # CRAWL_TARGETS 전체 순차 실행
  python pipeline.py crawl --target <name>          # 특정 타겟만
  python pipeline.py crawl --target <name> --max-pages N  # 페이지 수 override
  python pipeline.py crawl --add-url <url> [<url> ...]
  python pipeline.py crawl --add-pdf <file> [<file> ...]
  python pipeline.py parse
  python pipeline.py enrich [--model MODEL] [--limit N] [--ollama-url URL]
  python pipeline.py inspect [--stage raw|parsed|knowledge] [--n N]
  python pipeline.py stats
"""

import argparse
import json
import os
import re
import sys
from collections import deque
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from crawler.fetcher import Fetcher
from crawler.parser import parse_html, parse_board_list
from crawler.pdf_handler import process_local_pdf, process_downloaded_pdf
from crawler.store import Store
from crawler.targets import CRAWL_TARGETS, DEFAULT_MAX_PAGES

console = Console()

DATA_DIR = Path(__file__).parent / "data"


# ──────────────────────────────────────────────
# Stage 1: Crawl
# ──────────────────────────────────────────────

def cmd_crawl(args):
    session = None
    if args.login:
        username = args.username or os.environ.get("CNU_ID") or input("학번/아이디: ")
        password = args.password or os.environ.get("CNU_PW") or input("비밀번호: ")
        from crawler.login import login_portal
        console.print("[yellow]Playwright로 포털 로그인 중...[/yellow]")
        session = login_portal(username, password)
        console.print("[green]로그인 완료[/green]")

    store = Store(DATA_DIR)

    # 로컬 PDF 처리
    if args.add_pdf:
        _process_local_pdfs(args.add_pdf, store)
        _print_crawl_summary(store)
        return

    # 특정 URL 수집
    if args.add_url:
        fetcher = Fetcher(args.add_url[0], session=session)
        for url in args.add_url:
            _fetch_one(url, fetcher, store)
        _print_crawl_summary(store)
        return

    # CRAWL_TARGETS 기반 BFS
    targets = CRAWL_TARGETS
    if args.target:
        targets = [t for t in CRAWL_TARGETS if t["name"] == args.target]
        if not targets:
            names = ", ".join(t["name"] for t in CRAWL_TARGETS)
            console.print(f"[red]타겟 '{args.target}' 없음. 사용 가능: {names}[/red]")
            return

    all_prefixes = {t["url"] for t in CRAWL_TARGETS}

    for entry in targets:
        max_p = args.max_pages if args.max_pages != DEFAULT_MAX_PAGES else (
            entry["max_pages"] if entry["max_pages"] != -1 else DEFAULT_MAX_PAGES
        )
        blocked = all_prefixes - {entry["url"]}
        console.print(f"\n[bold]▶ {entry['name']}[/bold]  {entry['url']}  (최대 {max_p}페이지)")
        fetcher = Fetcher(entry["url"], session=session)
        _crawl_bfs(entry["url"], max_p, fetcher, store, blocked_prefixes=blocked)

    _print_crawl_summary(store)


def _crawl_bfs(
    start_url: str,
    max_pages: int,
    fetcher: Fetcher,
    store: Store,
    blocked_prefixes: frozenset[str] = frozenset(),
):
    queue = deque([start_url])
    visited: set[str] = set()
    count = 0

    def _allowed_links(url: str, html: str) -> list[str]:
        return [
            link for link in fetcher.get_links(url, html)
            if not any(link.startswith(p) for p in blocked_prefixes)
        ]

    with console.status("[bold green]크롤링 중...") as status:
        while queue and count < max_pages:
            url = queue.popleft()
            if url in visited:
                continue
            visited.add(url)

            cached_html = DATA_DIR / "raw" / f"{store.url_hash(url)}.html"

            if store.is_seen(url):
                if cached_html.exists():
                    html = cached_html.read_text(encoding="utf-8", errors="ignore")
                    for link in _allowed_links(url, html):
                        if link not in visited:
                            queue.append(link)
                continue

            status.update(f"[bold green][{count+1}/{max_pages}] {url[:80]}")
            result = _fetch_one(url, fetcher, store)
            if result:
                count += 1
                if cached_html.exists():
                    html = cached_html.read_text(encoding="utf-8", errors="ignore")
                    for link in _allowed_links(url, html):
                        if link not in visited:
                            queue.append(link)

    console.print(f"\n[bold]BFS 완료: {count}개 페이지 수집[/bold]")


def _fetch_one(url: str, fetcher: Fetcher, store: Store) -> bool:
    """단일 URL 수집. 성공 시 True."""
    result = fetcher.get_binary(url)
    if result is None:
        _log_error(url, "fetch failed or robots disallowed")
        return False

    content, content_type = result

    # HWP
    if "hwp" in content_type.lower() or url.lower().endswith((".hwp", ".hwpx")):
        store.save_raw_hwp(url, content)
        store.mark_seen(url)
        console.print(f"  [cyan]HWP  {url[:80]}[/cyan]")
        return True

    # PDF
    if "pdf" in content_type.lower() or url.lower().endswith(".pdf"):
        pdf_path = store.save_raw_pdf(url, content)
        store.mark_seen(url)
        console.print(f"  [blue]PDF  {url[:80]}[/blue]")
        return True

    # HTML
    if "html" in content_type.lower():
        try:
            html = content.decode(
                _detect_encoding(content), errors="replace"
            )
        except Exception:
            html = content.decode("utf-8", errors="replace")

        store.save_raw_html(url, html)
        store.mark_seen(url)
        console.print(f"  [green]HTML {url[:80]}[/green]")
        return True

    return False


def _collect_pdf_paths(inputs: list[str]) -> list[Path]:
    """파일 경로 또는 디렉토리를 받아 PDF 파일 목록 반환."""
    result = []
    for inp in inputs:
        p = Path(inp)
        if p.is_dir():
            pdfs = sorted(p.rglob("*.pdf"))
            if not pdfs:
                console.print(f"  [yellow]PDF 없음: {inp}/[/yellow]")
            result.extend(pdfs)
        elif p.is_file() and p.suffix.lower() == ".pdf":
            result.append(p)
        else:
            console.print(f"  [red]없음 또는 PDF 아님: {inp}[/red]")
    return result


def _process_local_pdfs(paths: list[str], store: Store):
    pdf_files = _collect_pdf_paths(paths)
    if not pdf_files:
        console.print("[yellow]처리할 PDF 파일이 없어요.[/yellow]")
        return
    console.print(f"처리할 PDF: {len(pdf_files)}개")
    for pdf_path in pdf_files:
        rec = process_local_pdf(str(pdf_path))
        if rec is None:
            console.print(f"  [red]읽기 실패: {pdf_path}[/red]")
            continue
        store.append_parsed(rec, "pdfs")
        console.print(f"  [blue]PDF(local) {pdf_path.name}[/blue]")


def _detect_encoding(content: bytes) -> str:
    import chardet
    detected = chardet.detect(content[:4096])
    return detected.get("encoding") or "utf-8"


def _log_error(url: str, reason: str):
    error_file = DATA_DIR / "errors.log"
    with open(error_file, "a", encoding="utf-8") as f:
        f.write(f"{url}\t{reason}\n")


def _print_crawl_summary(store: Store):
    s = store.stats()
    table = Table(title="[Stage 1 완료] 크롤링 결과", show_header=True)
    table.add_column("항목", style="bold")
    table.add_column("개수", justify="right")
    table.add_column("크기", justify="right")
    table.add_row("수집 HTML", str(s["raw_html"]["count"]), f"{s['raw_html']['size_mb']:.1f} MB")
    table.add_row("수집 PDF", str(s["raw_pdf"]["count"]), f"{s['raw_pdf']['size_mb']:.1f} MB")
    table.add_row("수집 HWP", str(s["raw_hwp"]["count"]), f"{s['raw_hwp']['size_mb']:.1f} MB (텍스트 미추출)")
    console.print(table)
    console.print("\n[bold]다음 단계:[/bold]")
    console.print("  python pipeline.py inspect --stage raw")
    console.print("  python pipeline.py parse")


# ──────────────────────────────────────────────
# Stage 2: Parse
# ──────────────────────────────────────────────

def cmd_parse(args):
    store = Store(DATA_DIR)
    raw_dir = DATA_DIR / "raw"
    raw_pdf_dir = DATA_DIR / "raw_pdf"

    html_files = list(raw_dir.glob("*.html"))
    pdf_files = list(raw_pdf_dir.glob("*.pdf"))
    total = len(html_files) + len(pdf_files)

    console.print(f"파싱 대상: HTML {len(html_files)}개, PDF {len(pdf_files)}개")

    # 파싱 완료 기록: parsed JSONL의 url_hash만 (raw 메타 파일 제외)
    already_parsed: set[str] = set()
    for kind in ("pages", "boards", "pdfs"):
        path = DATA_DIR / "parsed" / f"{kind}.jsonl"
        if path.exists():
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        already_parsed.add(json.loads(line)["url_hash"])
                    except (json.JSONDecodeError, KeyError):
                        pass

    hash_to_url = _load_hash_url_map(store)

    done = 0
    with console.status("[bold green]파싱 중...") as status:
        for html_file in html_files:
            h = html_file.stem
            if h in already_parsed:
                continue

            url = hash_to_url.get(h, f"unknown://{h}")
            html = html_file.read_text(encoding="utf-8", errors="ignore")
            status.update(f"[bold green][{done+1}/{total}] {url[:80]}")

            try:
                # 게시판 목록 페이지는 개별 게시글 URL로 BFS에서 처리되므로 건너뜀
                if re.search(r"/_prog/_board/", url) and "mode=V" not in url:
                    done += 1
                    continue

                rec = parse_html(url, html)
                if rec is None:
                    done += 1
                    continue
                kind = "boards" if rec["source_type"] == "board" else "pages"
                store.append_parsed(rec, kind)

                # 첨부 PDF 처리
                for att in rec.get("attachments", []):
                    att_url = att.get("url", "")
                    if att_url.lower().endswith(".pdf") or "download" in att_url.lower():
                        _try_parse_attachment_pdf(att_url, store, raw_pdf_dir)

                done += 1
            except Exception as e:
                _log_error(url, str(e))

        for pdf_file in pdf_files:
            h = pdf_file.stem
            if h in already_parsed:
                continue
            source_url = hash_to_url.get(h, f"pdf://{h}")
            status.update(f"[bold green][{done+1}/{total}] {pdf_file.name}")
            try:
                rec = process_downloaded_pdf(pdf_file, source_url)
                store.append_parsed(rec, "pdfs")
                done += 1
            except Exception as e:
                _log_error(source_url, str(e))

    _print_parse_summary(store)


def _try_parse_attachment_pdf(att_url: str, store: Store, raw_pdf_dir: Path):
    h = store.url_hash(att_url)
    pdf_path = raw_pdf_dir / f"{h}.pdf"
    if pdf_path.exists() and not store.is_seen(att_url):
        try:
            rec = process_downloaded_pdf(pdf_path, att_url)
            store.append_parsed(rec, "pdfs")
        except Exception:
            pass


def _load_hash_url_map(store: Store) -> dict[str, str]:
    """각 raw 파일의 사이드카 .json 메타 + parsed JSONL 에서 hash → url 매핑 복원."""
    return store.load_url_map()


def _print_parse_summary(store: Store):
    s = store.stats()
    table = Table(title="[Stage 2 완료] 파싱 결과", show_header=True)
    table.add_column("종류", style="bold")
    table.add_column("레코드 수", justify="right")
    table.add_row("pages.jsonl", str(s["parsed"]["pages"]))
    table.add_row("boards.jsonl", str(s["parsed"]["boards"]))
    table.add_row("pdfs.jsonl", str(s["parsed"]["pdfs"]))
    console.print(table)
    console.print("\n[bold]다음 단계:[/bold]")
    console.print("  python pipeline.py inspect --stage parsed")


# ──────────────────────────────────────────────
# Stage 3: Enrich
# ──────────────────────────────────────────────

DEFAULT_OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "exaone-deep:32b")
DEFAULT_VLLM_MODEL = os.environ.get("VLLM_MODEL", "LGAI-EXAONE/EXAONE-Deep-32B")
DEFAULT_VLLM_URL = f"http://localhost:{os.environ.get('VLLM_PORT', '8000')}"

# 서버별 동시 요청 수 (서버의 OLLAMA_NUM_PARALLEL 값에 맞춰 설정)
# 서버 추가/제거 시 이 dict만 수정하면 됩니다.
OLLAMA_SERVERS: dict[str, int] = {
    "http://localhost:11434": 35,           # 로컬 서버 (OLLAMA_NUM_PARALLEL=35)
    "http://168.188.125.185:11434": 5,   # 원격 서버 (비활성)
}


def cmd_enrich(args):
    from enricher.ollama_client import OllamaPool, VllmClient
    from enricher.enricher import enrich_all

    backend = args.backend or "ollama"
    limit = args.limit or None

    if backend == "vllm":
        model = args.model or DEFAULT_VLLM_MODEL
        url = args.ollama_url or DEFAULT_VLLM_URL
        client = VllmClient(base_url=url, model=model)
        server_name = f"vllm ({url})"
        start_hint = f"  vllm serve {model} --dtype bfloat16"
        if not client.is_available():
            console.print(f"[red]{server_name} 서버에 연결할 수 없습니다.[/red]")
            console.print(f"  서버를 먼저 실행하세요:\n{start_hint}")
            return
    else:
        model = args.model or DEFAULT_OLLAMA_MODEL
        # --ollama-url 지정 시 해당 서버만 사용 (단일 워커)
        if args.ollama_url:
            servers = {args.ollama_url: 1}
        else:
            servers = OLLAMA_SERVERS
        client = OllamaPool(servers=servers, model=model)
        if not client.is_available():
            console.print("[red]연결 가능한 Ollama 서버가 없습니다.[/red]")
            console.print("  ollama serve 후 재시도하세요.")
            return
        console.print(
            f"[green]Ollama 서버 {len(servers)}개, 총 워커 {client.total_workers}개[/green]"
        )

    knowledge_dir = DATA_DIR / "knowledge"
    result = enrich_all(
        parsed_dir=DATA_DIR / "parsed",
        knowledge_dir=knowledge_dir,
        client=client,
        limit=limit,
        resume=True,
    )

    _print_enrich_summary(result, knowledge_dir)


def _print_enrich_summary(result: dict, knowledge_dir: Path):
    table = Table(title="[Stage 3 완료] 지식 가공 결과", show_header=True)
    table.add_column("항목", style="bold")
    table.add_column("값", justify="right")
    table.add_row("처리 성공", str(result["success"]))
    table.add_row("처리 실패", str(result["failed"]))
    console.print(table)

    if result["topic_counter"]:
        t2 = Table(title="주제 분포", show_header=True)
        t2.add_column("주제", style="bold")
        t2.add_column("개수", justify="right")
        for topic, cnt in result["topic_counter"].most_common():
            t2.add_row(topic, str(cnt))
        console.print(t2)

    if result["failed"]:
        console.print(f"  실패 목록: {knowledge_dir / 'errors.log'}")

    console.print("\n[bold]다음 단계:[/bold]")
    console.print("  python pipeline.py inspect --stage knowledge")


# ──────────────────────────────────────────────
# Inspect
# ──────────────────────────────────────────────

def cmd_inspect(args):
    stage = args.stage or "parsed"
    n = args.n or 5

    if stage == "raw":
        _inspect_raw(n)
    elif stage == "knowledge":
        _inspect_knowledge(n)
    else:
        _inspect_parsed(n)


def _inspect_raw(n: int):
    raw_dir = DATA_DIR / "raw"
    files = sorted(raw_dir.glob("*.html"), key=lambda f: f.stat().st_mtime, reverse=True)
    total = len(files)
    console.print(f"\n[bold]Raw HTML 파일 — 총 {total}개, 최신 {min(n, total)}개 표시[/bold]\n")

    table = Table(show_header=True, header_style="bold")
    table.add_column("저장시각", style="dim", width=20)
    table.add_column("크기", justify="right", width=8)
    table.add_column("URL", no_wrap=False)

    for f in files[:n]:
        size_kb = f.stat().st_size / 1024
        # 메타 파일에서 URL 읽기
        meta_file = raw_dir / f"{f.stem}.json"
        if meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                url = meta.get("url", f.stem)
                saved_at = meta.get("saved_at", "")
            except Exception:
                url, saved_at = f.stem, ""
        else:
            url, saved_at = f.stem, ""
        table.add_row(saved_at, f"{size_kb:.1f} KB", url)

    console.print(table)


def _inspect_knowledge(n: int):
    path = DATA_DIR / "knowledge" / "enriched.jsonl"
    if not path.exists():
        console.print("[yellow]data/knowledge/enriched.jsonl 없음. enrich를 먼저 실행하세요.[/yellow]")
        return

    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                pass

    console.print(f"\n[bold]enriched.jsonl[/bold] — 총 {len(records)}개")
    for rec in records[:n]:
        title = rec.get("title", "")[:60]
        topic = rec.get("topic", "")
        questions = rec.get("expected_questions") or []
        qa_pairs = rec.get("qa_pairs") or []
        key_facts = rec.get("key_facts") or []

        q_preview = "\n".join(f"  Q: {q}" for q in questions[:3])
        kf_preview = "  " + " | ".join(f"{kf.get('key')}={kf.get('value')}" for kf in key_facts[:3])

        console.print(Panel(
            f"[bold]{title}[/bold]  [cyan][{topic}][/cyan]\n"
            f"[dim]{rec.get('url', '')}[/dim]\n"
            f"핵심정보: {kf_preview}\n"
            f"예상질문:\n{q_preview}\n"
            f"QA쌍: {len(qa_pairs)}개",
            expand=False,
        ))


def _inspect_parsed(n: int):
    for kind in ("pages", "boards", "pdfs"):
        path = DATA_DIR / "parsed" / f"{kind}.jsonl"
        if not path.exists():
            continue
        records = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

        if not records:
            continue

        console.print(f"\n[bold]{kind}.jsonl[/bold] — 총 {len(records)}개")
        for rec in records[:n]:
            title = rec.get("title") or rec.get("source", "")[:60]
            text_preview = (rec.get("text") or "")[:150].replace("\n", " ")
            table_count = len(rec.get("tables", []))
            att_count = len(rec.get("attachments", []))
            console.print(Panel(
                f"[bold]{title}[/bold]\n"
                f"[dim]{rec.get('url') or rec.get('source', '')}[/dim]\n"
                f"{text_preview}...\n"
                f"[cyan]표: {table_count}개  첨부: {att_count}개[/cyan]",
                expand=False,
            ))


# ──────────────────────────────────────────────
# Stats
# ──────────────────────────────────────────────

def cmd_stats(args):
    store = Store(DATA_DIR)
    s = store.stats()
    errors = 0
    error_file = DATA_DIR / "errors.log"
    if error_file.exists():
        errors = sum(1 for _ in open(error_file, encoding="utf-8"))

    table = Table(title="파이프라인 현황", show_header=True)
    table.add_column("단계", style="bold")
    table.add_column("항목")
    table.add_column("개수", justify="right")
    table.add_column("크기", justify="right")

    table.add_row("Stage 1 (Raw)", "HTML", str(s["raw_html"]["count"]), f"{s['raw_html']['size_mb']:.1f} MB")
    table.add_row("", "PDF", str(s["raw_pdf"]["count"]), f"{s['raw_pdf']['size_mb']:.1f} MB")
    table.add_row("", "HWP", str(s["raw_hwp"]["count"]), f"{s['raw_hwp']['size_mb']:.1f} MB")
    table.add_row("Stage 2 (Parsed)", "pages.jsonl", str(s["parsed"]["pages"]), "")
    table.add_row("", "boards.jsonl", str(s["parsed"]["boards"]), "")
    table.add_row("", "pdfs.jsonl", str(s["parsed"]["pdfs"]), "")

    knowledge_count = 0
    enriched_path = DATA_DIR / "knowledge" / "enriched.jsonl"
    if enriched_path.exists():
        with open(enriched_path, encoding="utf-8") as ef:
            knowledge_count = sum(1 for _ in ef)
    table.add_row("Stage 3 (Knowledge)", "enriched.jsonl", str(knowledge_count), "")

    table.add_row("오류", "errors.log", str(errors), "")

    console.print(table)


# ──────────────────────────────────────────────
# CLI 진입점
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="충남대 QA 데이터 수집 파이프라인")
    sub = parser.add_subparsers(dest="cmd", required=True)

    # crawl
    p_crawl = sub.add_parser("crawl", help="Stage 1: 크롤링 (raw/ 저장)")
    p_crawl.add_argument("--target", help="특정 타겟만 실행 (CRAWL_TARGETS의 name)")
    p_crawl.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="페이지 수 override (미지정 시 타겟별 설정 사용)")
    p_crawl.add_argument("--login", action="store_true", help="포털 로그인 후 크롤링")
    p_crawl.add_argument("--username", help="학번 (또는 환경변수 CNU_ID)")
    p_crawl.add_argument("--password", help="비밀번호 (또는 환경변수 CNU_PW)")
    p_crawl.add_argument("--add-url", nargs="+", metavar="URL", help="특정 URL만 수집")
    p_crawl.add_argument("--add-pdf", nargs="+", metavar="FILE_OR_DIR", help="로컬 PDF 파일 또는 디렉토리 추가 (디렉토리면 하위 PDF 전체)")

    # parse
    p_parse = sub.add_parser("parse", help="Stage 2: raw/ → parsed/ JSONL 변환")

    # enrich
    p_enrich = sub.add_parser("enrich", help="Stage 3: parsed/ → knowledge/ LLM 가공")
    p_enrich.add_argument("--backend", choices=["ollama", "vllm"], default="vllm", help="추론 백엔드 (기본: vllm)")
    p_enrich.add_argument("--model", help="모델명 (기본: 백엔드별 자동 설정)")
    p_enrich.add_argument("--limit", type=int, help="처리할 최대 레코드 수 (테스트용)")
    p_enrich.add_argument("--ollama-url", help="서버 주소 (기본: 백엔드별 자동 설정)")

    # inspect
    p_inspect = sub.add_parser("inspect", help="수집/파싱 결과 확인")
    p_inspect.add_argument("--stage", choices=["raw", "parsed", "knowledge"], default="parsed")
    p_inspect.add_argument("--n", type=int, default=5, help="샘플 개수")

    # stats
    p_stats = sub.add_parser("stats", help="전체 현황")

    args = parser.parse_args()

    dispatch = {
        "crawl": cmd_crawl,
        "parse": cmd_parse,
        "enrich": cmd_enrich,
        "inspect": cmd_inspect,
        "stats": cmd_stats,
    }
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
