#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-fig1_minimal_a40_smoke_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/workspace/thymic_project/paper/aaai_3}"

cd "$ROOT/src"

if [ -x "../.venv/bin/python" ]; then
  PY="../.venv/bin/python"
else
  PY="python"
fi

"$PY" evaluate_fig1.py \
  --run-id "$RUN_ID" \
  --seeds 0:2 \
  --no-mlp \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
