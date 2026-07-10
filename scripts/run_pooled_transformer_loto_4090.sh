#!/usr/bin/env bash
set -euo pipefail

ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
RUN_PREFIX="${RUN_PREFIX:-pooled_transformer_loto_4090_$(date +%Y%m%d_%H%M%S)_server}"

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

ALL_TRAPS=(
  common_driver
  proxy_variable
  delayed_effect
  regime_switch
  seasonal_confounding
)

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

for HELD_OUT in "${ALL_TRAPS[@]}"; do
  TRAIN_TRAPS=()
  for TRAP in "${ALL_TRAPS[@]}"; do
    if [[ "$TRAP" != "$HELD_OUT" ]]; then
      TRAIN_TRAPS+=("$TRAP")
    fi
  done
  TRAIN_TRAPS_CSV="$(IFS=,; echo "${TRAIN_TRAPS[*]}")"
  RUN_ID="${RUN_PREFIX}_holdout_${HELD_OUT}"

  python evaluate_pooled_transformer.py \
    --run-id "$RUN_ID" \
    --train-seeds "$TRAIN_SEEDS" \
    --probe-seeds "$PROBE_SEEDS" \
    --test-seeds "$TEST_SEEDS" \
    --train-traps "$TRAIN_TRAPS_CSV" \
    --probe-traps "$TRAIN_TRAPS_CSV" \
    --test-traps "$HELD_OUT" \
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
done
