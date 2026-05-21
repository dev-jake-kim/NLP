#!/usr/bin/env python3
"""
데이터 초기화 스크립트

사용법:
  python reset.py           # 대화형 선택
  python reset.py --all     # 전체 초기화
  python reset.py --raw     # raw 데이터만
  python reset.py --parsed  # parsed 데이터만
  python reset.py --errors  # errors.log만
"""

import argparse
import shutil
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm

console = Console()
DATA_DIR = Path(__file__).parent / "data"

TARGETS = {
    "raw":     (DATA_DIR / "raw",      "Raw HTML  (data/raw/)"),
    "raw_pdf": (DATA_DIR / "raw_pdf",  "Raw PDF   (data/raw_pdf/)"),
    "raw_hwp": (DATA_DIR / "raw_hwp",  "Raw HWP   (data/raw_hwp/)"),
    "parsed":  (DATA_DIR / "parsed",   "Parsed    (data/parsed/*.jsonl)"),
    "errors":  (DATA_DIR / "errors.log", "Errors    (data/errors.log)"),
}


def _size_str(path: Path) -> str:
    if not path.exists():
        return "없음"
    if path.is_dir():
        files = list(path.iterdir())
        total = sum(f.stat().st_size for f in files if f.is_file())
        return f"{len(files)}개 / {total/1e6:.1f} MB"
    return f"{path.stat().st_size/1e3:.1f} KB"


def show_status():
    table = Table(title="현재 데이터 현황", show_header=True)
    table.add_column("키", style="dim")
    table.add_column("경로")
    table.add_column("크기", justify="right")
    for key, (path, label) in TARGETS.items():
        table.add_row(key, label, _size_str(path))
    console.print(table)


def clear_target(key: str):
    path, label = TARGETS[key]
    if not path.exists():
        console.print(f"  [dim]{label} — 없음, 건너뜀[/dim]")
        return
    if path.is_dir():
        shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)
    else:
        path.unlink()
    console.print(f"  [green]✓ {label} 삭제 완료[/green]")


def reset_all():
    for key in TARGETS:
        clear_target(key)


def interactive():
    show_status()
    console.print()

    options = {
        "1": ("전체 초기화", list(TARGETS.keys())),
        "2": ("Raw 데이터만 (HTML/PDF/HWP 파일 + 메타)", ["raw", "raw_pdf", "raw_hwp"]),
        "3": ("Parsed 데이터만", ["parsed"]),
        "4": ("errors.log만", ["errors"]),
    }

    console.print("[bold]초기화 대상 선택:[/bold]")
    for k, (label, _) in options.items():
        console.print(f"  [{k}] {label}")
    console.print("  [q] 취소")
    console.print()

    choice = input("선택 (1-5 / q): ").strip()
    if choice == "q" or choice not in options:
        console.print("취소")
        return

    label, keys = options[choice]
    if not Confirm.ask(f"[red]{label}[/red] 를 삭제하시겠습니까?"):
        console.print("취소")
        return

    for key in keys:
        clear_target(key)

    console.print("\n[bold green]초기화 완료[/bold green]")
    show_status()


def main():
    parser = argparse.ArgumentParser(description="데이터 초기화")
    parser.add_argument("--all",     action="store_true", help="전체 초기화")
    parser.add_argument("--raw",     action="store_true", help="raw HTML/PDF/HWP 파일 삭제")
    parser.add_argument("--parsed",  action="store_true", help="parsed JSONL만 삭제")
    parser.add_argument("--errors",  action="store_true", help="errors.log만 삭제")
    parser.add_argument("-y",        action="store_true", help="확인 없이 바로 실행")
    args = parser.parse_args()

    keys_to_clear = []
    if args.all:
        keys_to_clear = list(TARGETS.keys())
    elif args.raw:
        keys_to_clear = ["raw", "raw_pdf", "raw_hwp"]
    elif args.parsed:
        keys_to_clear = ["parsed"]
    elif args.errors:
        keys_to_clear = ["errors"]

    if not keys_to_clear:
        interactive()
        return

    show_status()
    console.print()

    if not args.y:
        labels = ", ".join(TARGETS[k][1] for k in keys_to_clear)
        if not Confirm.ask(f"[red]{labels}[/red] 를 삭제하시겠습니까?"):
            console.print("취소")
            return

    for key in keys_to_clear:
        clear_target(key)

    console.print("\n[bold green]초기화 완료[/bold green]")
    show_status()


if __name__ == "__main__":
    main()
