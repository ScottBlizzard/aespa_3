#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-fig1_tsfm_moirai_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
MOIRAI_MODEL="${MOIRAI_MODEL:-Salesforce/moirai-1.0-R-small}"
MOIRAI_DEVICE="${MOIRAI_DEVICE:-cuda}"
SEEDS="${SEEDS:-0:20}"
MOIRAI_SAMPLES="${MOIRAI_SAMPLES:-100}"
MOIRAI_PATCH_SIZE="${MOIRAI_PATCH_SIZE:-auto}"
MOIRAI_BATCH_SIZE="${MOIRAI_BATCH_SIZE:-16}"
CHRONOS_DEVICE="${CHRONOS_DEVICE:-cpu}"
CHRONOS_SAMPLES="${CHRONOS_SAMPLES:-20}"
HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export HF_ENDPOINT

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_tsfm_fig1.py \
  --run-id "$RUN_ID" \
  --seeds "$SEEDS" \
  --skip-chronos \
  --chronos-device "$CHRONOS_DEVICE" \
  --chronos-samples "$CHRONOS_SAMPLES" \
  --include-moirai \
  --moirai-model "$MOIRAI_MODEL" \
  --moirai-device "$MOIRAI_DEVICE" \
  --moirai-samples "$MOIRAI_SAMPLES" \
  --moirai-patch-size "$MOIRAI_PATCH_SIZE" \
  --moirai-batch-size "$MOIRAI_BATCH_SIZE" \
  --include-ridge \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
