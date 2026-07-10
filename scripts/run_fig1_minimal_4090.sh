#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-fig1_minimal_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_fig1.py \
  --run-id "$RUN_ID" \
  --seeds 0:40 \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

python summarize_results.py "../outputs/${RUN_ID}.json" \
  --md-path "../outputs/${RUN_ID}.md" \
  --fig-path "../analysis/paper_assets/${RUN_ID}_scatter.png" \
  >> "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
