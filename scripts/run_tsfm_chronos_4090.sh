#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-fig1_tsfm_chronos_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
CHRONOS_MODEL="${CHRONOS_MODEL:-amazon/chronos-t5-tiny}"
CHRONOS_DEVICE="${CHRONOS_DEVICE:-cpu}"
SEEDS="${SEEDS:-0:20}"
CHRONOS_SAMPLES="${CHRONOS_SAMPLES:-20}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_tsfm_fig1.py \
  --run-id "$RUN_ID" \
  --seeds "$SEEDS" \
  --chronos-model "$CHRONOS_MODEL" \
  --chronos-device "$CHRONOS_DEVICE" \
  --chronos-samples "$CHRONOS_SAMPLES" \
  --include-ridge \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
