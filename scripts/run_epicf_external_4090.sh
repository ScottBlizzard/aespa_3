#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-epicf_external_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

DATA_PATH="${DATA_PATH:-../external/epicf/single_policy_data.csv}"
ANCHORS="${ANCHORS:-42,55,62,69,76,90,104,118,132}"
HORIZON="${HORIZON:-21}"
LAG="${LAG:-21}"
TRAIN_COUNTIES="${TRAIN_COUNTIES:-90}"
PROBE_COUNTIES="${PROBE_COUNTIES:-30}"
TEST_COUNTIES="${TEST_COUNTIES:-33}"
EPOCHS="${EPOCHS:-45}"
BATCH_SIZE="${BATCH_SIZE:-512}"
DEVICE="${DEVICE:-cuda}"
D_MODEL="${D_MODEL:-96}"
LAYERS="${LAYERS:-3}"
NHEAD="${NHEAD:-4}"
SEED="${SEED:-0}"
INCLUDE_ANCHOR_FEATURE="${INCLUDE_ANCHOR_FEATURE:-1}"

ANCHOR_ARGS=()
if [[ "$INCLUDE_ANCHOR_FEATURE" == "1" ]]; then
  ANCHOR_ARGS+=(--include-anchor-feature)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_epicf_external.py \
  --run-id "$RUN_ID" \
  --data-path "$DATA_PATH" \
  --anchors "$ANCHORS" \
  --horizon "$HORIZON" \
  --lag "$LAG" \
  --train-counties "$TRAIN_COUNTIES" \
  --probe-counties "$PROBE_COUNTIES" \
  --test-counties "$TEST_COUNTIES" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --d-model "$D_MODEL" \
  --layers "$LAYERS" \
  --nhead "$NHEAD" \
  --seed "$SEED" \
  "${ANCHOR_ARGS[@]}" \
  --include-ridge \
  --include-persistence \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
