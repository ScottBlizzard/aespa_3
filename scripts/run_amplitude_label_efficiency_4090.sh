#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-amplitude_label_efficiency_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:160}"
BASE_PROBE_SEEDS="${BASE_PROBE_SEEDS:-0:160}"
TARGET_POOL_SEEDS="${TARGET_POOL_SEEDS:-0:160}"
TEST_SEEDS="${TEST_SEEDS:-160:220}"
TARGET_SCALES="${TARGET_SCALES:-0.5,1.5,2.0}"
BUDGETS="${BUDGETS:-5,10,20,40,80,160,320}"
STRATEGIES="${STRATEGIES:-random,acst,acst_diverse,acst_contrast}"
RANDOM_REPEATS="${RANDOM_REPEATS:-3}"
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

python evaluate_amplitude_label_efficiency.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --base-probe-seeds "$BASE_PROBE_SEEDS" \
  --target-pool-seeds "$TARGET_POOL_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --target-intervention-scales "$TARGET_SCALES" \
  --budgets "$BUDGETS" \
  --strategies "$STRATEGIES" \
  --random-repeats "$RANDOM_REPEATS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --d-model "$D_MODEL" \
  --layers "$LAYERS" \
  --nhead "$NHEAD" \
  --seed "$SEED" \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
