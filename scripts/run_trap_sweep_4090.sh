#!/usr/bin/env bash
set -euo pipefail

ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
BASE_RUN_ID="${BASE_RUN_ID:-trap_sweep_4090_$(date +%Y%m%d_%H%M%S)_server}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

for H in 12 24 48; do
  for NOISE in 0.04 0.08 0.12; do
    SAFE_NOISE="${NOISE/./p}"
    RUN_ID="${BASE_RUN_ID}_h${H}_noise${SAFE_NOISE}"
    python evaluate_fig1.py \
      --run-id "$RUN_ID" \
      --seeds 0:100 \
      --horizon "$H" \
      --noise-scale "$NOISE" \
      --include-oracle \
      --out-dir ../outputs \
      --asset-dir ../analysis/paper_assets \
      > "../outputs/log_${RUN_ID}.txt" 2>&1
    cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
    cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
  done
done
