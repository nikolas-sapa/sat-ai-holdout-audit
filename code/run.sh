#!/usr/bin/env bash
# One-command reproduction of every static number and the dynamic summary table.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ ! -f "$ROOT/data/scores.csv" ]; then "$ROOT/code/fetch.sh"; fi
export SAT2026_DIR="$ROOT/data"
cd "$ROOT/results"
python3 "$ROOT/code/analysis.py" > /dev/null
python3 "$ROOT/code/make_tables.py"
python3 "$ROOT/code/make_appendix.py"
python3 "$ROOT/code/dynamic_summary.py" > /dev/null
echo "reproduced: results.json tables.tex appendix.tex dynamic_summary.json"
