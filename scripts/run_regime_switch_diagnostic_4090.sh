#!/usr/bin/env bash
set -euo pipefail

ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
RUN_ID="${RUN_ID:-regime_switch_diagnostic_4090_$(date +%Y%m%d_%H%M%S)_server}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:160}"
BASE_PROBE_SEEDS="${BASE_PROBE_SEEDS:-0:160}"
REGIME_PROBE_SEEDS="${REGIME_PROBE_SEEDS:-0:160}"
TEST_SEEDS="${TEST_SEEDS:-160:220}"
BUDGETS="${BUDGETS:-0,5,10,20,40,80}"
SELECTION_STRATEGIES="${SELECTION_STRATEGIES:-random,acst,effect}"
RANDOM_REPEATS="${RANDOM_REPEATS:-3}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-1024}"
DEVICE="${DEVICE:-cuda}"
D_MODEL="${D_MODEL:-128}"
LAYERS="${LAYERS:-4}"
NHEAD="${NHEAD:-4}"
SEED="${SEED:-0}"
INCLUDE_TRAP_FEATURES="${INCLUDE_TRAP_FEATURES:-0}"
SKIP_IN_FAMILY="${SKIP_IN_FAMILY:-0}"

TRAP_FEATURE_ARGS=()
if [[ "$INCLUDE_TRAP_FEATURES" == "1" ]]; then
  TRAP_FEATURE_ARGS+=(--include-trap-features)
fi

IN_FAMILY_ARGS=()
if [[ "$SKIP_IN_FAMILY" == "1" ]]; then
  IN_FAMILY_ARGS+=(--skip-in-family)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_regime_switch_diagnostic.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --base-probe-seeds "$BASE_PROBE_SEEDS" \
  --regime-probe-seeds "$REGIME_PROBE_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --budgets "$BUDGETS" \
  --selection-strategies "$SELECTION_STRATEGIES" \
  --random-repeats "$RANDOM_REPEATS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --d-model "$D_MODEL" \
  --layers "$LAYERS" \
  --nhead "$NHEAD" \
  --seed "$SEED" \
  "${TRAP_FEATURE_ARGS[@]}" \
  "${IN_FAMILY_ARGS[@]}" \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
