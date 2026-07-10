#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-pooled_transformer_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:160}"
PROBE_SEEDS="${PROBE_SEEDS:-0:160}"
TEST_SEEDS="${TEST_SEEDS:-160:220}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-1024}"
DEVICE="${DEVICE:-cuda}"
D_MODEL="${D_MODEL:-128}"
LAYERS="${LAYERS:-4}"
NHEAD="${NHEAD:-4}"
INCLUDE_TRAP_FEATURES="${INCLUDE_TRAP_FEATURES:-0}"
SEED="${SEED:-0}"
TRAIN_INTERVENTION_SCALE="${TRAIN_INTERVENTION_SCALE:-1.0}"
PROBE_INTERVENTION_SCALE="${PROBE_INTERVENTION_SCALE:-1.0}"
TEST_INTERVENTION_SCALE="${TEST_INTERVENTION_SCALE:-1.0}"

TRAP_FEATURE_ARGS=()
if [[ "$INCLUDE_TRAP_FEATURES" == "1" ]]; then
  TRAP_FEATURE_ARGS+=(--include-trap-features)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_pooled_transformer.py \
  --run-id "$RUN_ID" \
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
  --train-intervention-scale "$TRAIN_INTERVENTION_SCALE" \
  --probe-intervention-scale "$PROBE_INTERVENTION_SCALE" \
  --test-intervention-scale "$TEST_INTERVENTION_SCALE" \
  "${TRAP_FEATURE_ARGS[@]}" \
  --include-ridge \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
