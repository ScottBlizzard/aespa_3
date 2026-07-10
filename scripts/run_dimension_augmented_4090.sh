#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-dimension_augmented_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TARGET_DIMS="${TARGET_DIMS:-8,12}"
TRAIN_SEEDS="${TRAIN_SEEDS:-0:160}"
PROBE_SEEDS="${PROBE_SEEDS:-0:160}"
TEST_SEEDS="${TEST_SEEDS:-160:220}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-1024}"
DEVICE="${DEVICE:-cuda}"
D_MODEL="${D_MODEL:-128}"
LAYERS="${LAYERS:-4}"
NHEAD="${NHEAD:-4}"
SEED="${SEED:-0}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_dimension_augmented.py \
  --run-id "$RUN_ID" \
  --target-dims "$TARGET_DIMS" \
  --train-seeds "$TRAIN_SEEDS" \
  --probe-seeds "$PROBE_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --d-model "$D_MODEL" \
  --layers "$LAYERS" \
  --nhead "$NHEAD" \
  --seed "$SEED" \
  --include-ridge \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
