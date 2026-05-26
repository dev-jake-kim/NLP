import json
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, MofNCompleteColumn

from .chunker import chunk_text
from .ollama_client import OllamaClient
from .prompts import enrich_prompt, TOPIC_LIST

console = Console()

_REQUIRED_KEYS = {"topic", "key_facts", "expected_questions"}


def _load_parsed(parsed_dir: Path) -> list[dict]:
    records = []
    for kind in ("pages", "boards", "pdfs"):
        path = parsed_dir / f"{kind}.jsonl"
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return records


def _load_enriched_keys(knowledge_dir: Path) -> set[tuple[str, int]]:
    """(url_hash, chunk_index) 쌍으로 완료 여부 추적. enriched + knowledgeless 모두 확인."""
    seen: set[tuple[str, int]] = set()
    for filename in ("enriched.jsonl", "knowledgeless.jsonl"):
        path = knowledge_dir / filename
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    seen.add((rec["url_hash"], rec.get("chunk_index", 0)))
                except (json.JSONDecodeError, KeyError):
                    pass
    return seen


def _sanitize(llm_output: dict) -> dict:
    """누락된 키를 빈 기본값으로 채운다."""
    valid_topics = set(TOPIC_LIST)
    topic = llm_output.get("topic", "기타")
    if topic not in valid_topics:
        topic = "기타"
    return {
        "topic": topic,
        "key_facts": llm_output.get("key_facts") or [],
        "expected_questions": llm_output.get("expected_questions") or [],
        "qa_pairs": [],
    }


def _build_record(parsed: dict, llm: dict, chunk_index: int, chunk_total: int, chunk_text: str = "") -> dict:
    sanitized = _sanitize(llm)
    return {
        "url_hash": parsed.get("url_hash", ""),
        "url": parsed.get("url") or parsed.get("source", ""),
        "title": parsed.get("title", ""),
        "source_type": parsed.get("source_type", ""),
        "fetched_at": parsed.get("fetched_at", ""),
        "chunk_index": chunk_index,
        "chunk_total": chunk_total,
        **sanitized,
        "clean_text": chunk_text,
        "enriched_at": datetime.now().isoformat(timespec="seconds"),
    }


def enrich_all(
    parsed_dir: Path,
    knowledge_dir: Path,
    client: OllamaClient,
    limit: int | None = None,
    resume: bool = True,
) -> dict:
    knowledge_dir.mkdir(parents=True, exist_ok=True)
    out_path = knowledge_dir / "enriched.jsonl"
    empty_path = knowledge_dir / "knowledgeless.jsonl"
    err_path = knowledge_dir / "errors.log"

    records = _load_parsed(parsed_dir)

    # 청킹: 각 레코드를 (rec, chunk_index, chunk_total, chunk_text) 튜플로 펼침
    work_items: list[tuple[dict, int, int, str]] = []
    for rec in records:
        chunks = chunk_text(rec.get("text") or "")
        for i, ct in enumerate(chunks):
            work_items.append((rec, i, len(chunks), ct))

    if resume:
        done_keys = _load_enriched_keys(knowledge_dir)
        work_items = [
            item for item in work_items
            if (item[0].get("url_hash", ""), item[1]) not in done_keys
        ]

    if limit:
        work_items = work_items[:limit]

    total = len(work_items)
    n_workers = getattr(client, "total_workers", 1)
    console.print(f"처리 대상: {total}개 청크 (모델: {client.model}, 병렬: {n_workers})")

    success = 0
    failed = 0
    topic_counter: Counter = Counter()
    lock = threading.Lock()

    with (
        open(out_path, "a", encoding="utf-8") as out_f,
        open(empty_path, "a", encoding="utf-8") as empty_f,
        open(err_path, "a", encoding="utf-8") as err_f,
        Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            MofNCompleteColumn(),
            console=console,
        ) as progress,
    ):
        task = progress.add_task("지식 가공 중...", total=total)

        def _process(item: tuple) -> None:
            nonlocal success, failed
            rec, chunk_idx, chunk_total, ct = item
            url = rec.get("url") or rec.get("source", "")
            try:
                prompt = enrich_prompt(rec, chunk_text=ct, include_tables=(chunk_idx == 0))
                llm_output = client.generate_json(prompt)
                knowledge_rec = _build_record(rec, llm_output, chunk_idx, chunk_total, ct)

                has_knowledge = bool(knowledge_rec["key_facts"] or knowledge_rec["expected_questions"])
                with lock:
                    if has_knowledge:
                        out_f.write(json.dumps(knowledge_rec, ensure_ascii=False) + "\n")
                        out_f.flush()
                        topic_counter[knowledge_rec["topic"]] += 1
                    else:
                        empty_f.write(json.dumps(knowledge_rec, ensure_ascii=False) + "\n")
                        empty_f.flush()
                    success += 1
            except Exception as e:
                with lock:
                    err_f.write(f"{url}\tchunk={chunk_idx}\t{e}\n")
                    err_f.flush()
                    failed += 1

        with ThreadPoolExecutor(max_workers=n_workers) as executor:
            futures = [executor.submit(_process, item) for item in work_items]
            for _ in as_completed(futures):
                progress.advance(task)

    return {"success": success, "failed": failed, "topic_counter": topic_counter}
