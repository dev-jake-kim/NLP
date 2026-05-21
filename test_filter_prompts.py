"""
필터 프롬프트 후보 4개를 enriched.jsonl에서 추출한 20개 청크로 테스트.

의미 있는 청크 (label=True):  qa_pairs >= 2 AND len(clean_text) > 100
무의미한 청크 (label=False):  qa_pairs == 0 AND key_facts == 0 AND len(clean_text) < 80

각 후보에 대해 TP/FP/TN/FN 집계 후 Precision/Recall/Accuracy 출력.
"""

import json
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent))
from enricher.ollama_client import OllamaClient
from enricher.prompts import filter_prompt_a, filter_prompt_b, filter_prompt_c, filter_prompt_d

ENRICHED = Path("data/knowledge/enriched.jsonl")
N_EACH = 10
console = Console()


def load_test_data() -> list[tuple[dict, str, bool]]:
    """(record, clean_text, label) 튜플 반환. label=True: 의미 있음."""
    meaningful: list[tuple[dict, str]] = []
    empty: list[tuple[dict, str]] = []

    with open(ENRICHED, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            text = rec.get("clean_text") or ""
            qa = rec.get("qa_pairs") or []
            kf = rec.get("key_facts") or []

            if len(qa) >= 2 and len(text) > 100 and len(meaningful) < N_EACH:
                meaningful.append((rec, text))
            elif not qa and not kf and len(text) < 80 and len(empty) < N_EACH:
                empty.append((rec, text))

            if len(meaningful) >= N_EACH and len(empty) >= N_EACH:
                break

    if len(meaningful) < N_EACH or len(empty) < N_EACH:
        console.print(f"[yellow]경고: 의미있는 {len(meaningful)}개, 무의미 {len(empty)}개 수집됨[/yellow]")

    data: list[tuple[dict, str, bool]] = []
    for rec, text in meaningful:
        data.append((rec, text, True))
    for rec, text in empty:
        data.append((rec, text, False))
    return data


def decide_a(result: dict) -> bool:
    return bool(result.get("has_content", True))


def decide_b(result: dict) -> bool:
    return bool(result.get("has_content", True))


def decide_c(result: dict) -> bool:
    return bool(result.get("has_content", True))


def decide_d(result: dict) -> bool:
    return int(result.get("content_score", 5)) >= 2


def run_candidate(name: str, prompt_fn, decide_fn, data: list, client: OllamaClient) -> dict:
    tp = fp = tn = fn = 0
    errors = 0

    console.print(f"\n[bold cyan]── {name} ──[/bold cyan]")
    for i, (rec, text, label) in enumerate(data):
        result = {}
        try:
            if name == "C (통합)":
                prompt = prompt_fn(rec, chunk_text=text, include_tables=False)
            else:
                prompt = prompt_fn(text)
            result = client.generate_json(prompt)
            predicted = decide_fn(result)
        except Exception as e:
            console.print(f"  [{i+1}] ERROR: {e}")
            errors += 1
            predicted = True  # 오류 시 보수적으로 meaningful 처리

        kind = "meaningful" if label else "empty"
        icon = "✓" if predicted == label else "✗"
        detail = result.get("reason") or result.get("content_score", "")
        console.print(f"  [{i+1}] {icon} label={kind:9s} pred={'Y' if predicted else 'N'}  {str(detail)[:60]}")

        if label and predicted:
            tp += 1
        elif label and not predicted:
            fn += 1
        elif not label and predicted:
            fp += 1
        else:
            tn += 1

    total = tp + fp + tn + fn
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    accuracy = (tp + tn) / total if total else 0

    return {
        "name": name,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "precision": precision,
        "recall": recall,
        "accuracy": accuracy,
        "errors": errors,
    }


def print_summary(results: list[dict]) -> None:
    table = Table(title="필터 프롬프트 후보 비교", show_lines=True)
    table.add_column("Candidate", style="bold")
    table.add_column("TP", justify="right")
    table.add_column("FP", justify="right")
    table.add_column("TN", justify="right")
    table.add_column("FN", justify="right")
    table.add_column("Precision", justify="right")
    table.add_column("Recall", justify="right")
    table.add_column("Accuracy", justify="right", style="bold green")
    table.add_column("Errors", justify="right")

    for r in results:
        table.add_row(
            r["name"],
            str(r["tp"]),
            str(r["fp"]),
            str(r["tn"]),
            str(r["fn"]),
            f"{r['precision']:.0%}",
            f"{r['recall']:.0%}",
            f"{r['accuracy']:.0%}",
            str(r["errors"]),
        )

    console.print()
    console.print(table)

    best = max(results, key=lambda x: x["accuracy"])
    console.print(f"\n[bold green]최고 정확도: {best['name']} ({best['accuracy']:.0%})[/bold green]")
    console.print("enricher.py에 통합할 후보를 위 결과를 보고 선택하세요.")


def main() -> None:
    client = OllamaClient()
    if not client.is_available():
        console.print("[red]Ollama 서버에 연결할 수 없습니다. ollama serve 실행 후 재시도[/red]")
        sys.exit(1)

    console.print(f"[bold]모델:[/bold] {client.model}")
    console.print("테스트 데이터 로딩 중...")
    data = load_test_data()
    console.print(f"의미 있는 청크: {sum(1 for _,_,l in data if l)}개 / 무의미: {sum(1 for _,_,l in data if not l)}개")

    candidates = [
        ("A (Binary)", filter_prompt_a, decide_a),
        ("B (Reason)", filter_prompt_b, decide_b),
        ("C (통합)", filter_prompt_c, decide_c),
        ("D (Score)", filter_prompt_d, decide_d),
    ]

    results = []
    for name, prompt_fn, decide_fn in candidates:
        r = run_candidate(name, prompt_fn, decide_fn, data, client)
        results.append(r)

    print_summary(results)


if __name__ == "__main__":
    main()
