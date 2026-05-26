#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

elapsed() {
    local s=$1
    printf "%dh %02dm %02ds" $((s/3600)) $((s%3600/60)) $((s%60))
}

total_start=$SECONDS

echo "=== [1/3] crawl ==="
t=$SECONDS
python pipeline.py crawl "$@"
echo "    소요: $(elapsed $((SECONDS-t)))"

echo ""
echo "=== [2/3] parse ==="
t=$SECONDS
python pipeline.py parse
echo "    소요: $(elapsed $((SECONDS-t)))"

echo ""
echo "=== [3/3] enrich ==="
t=$SECONDS
python pipeline.py enrich
echo "    소요: $(elapsed $((SECONDS-t)))"

echo ""
echo "=== 완료 — 총 소요: $(elapsed $((SECONDS-total_start))) ==="
