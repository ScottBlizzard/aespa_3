#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-rollout_ablation_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:120}"
TEST_SEEDS="${TEST_SEEDS:-120:180}"
EPOCHS="${EPOCHS:-30}"
BATCH_SIZE="${BATCH_SIZE:-768}"
DEVICE="${DEVICE:-cuda}"
EDIT_ALPHAS="${EDIT_ALPHAS:-0,0.25,0.5,0.75,1.0}"
VARIANTS="${VARIANTS:-no_edit,final_edit,persistent_edit}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_rollout_ablation.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --edit-alphas "$EDIT_ALPHAS" \
  --variants "$VARIANTS" \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
