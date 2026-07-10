#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-representation_probe_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:80}"
PROBE_SEEDS="${PROBE_SEEDS:-0:80}"
TEST_SEEDS="${TEST_SEEDS:-80:120}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-512}"
DEVICE="${DEVICE:-cuda}"
PROBE_RIDGE="${PROBE_RIDGE:-1e-2}"
INCLUDE_TRAP_FEATURES="${INCLUDE_TRAP_FEATURES:-0}"

TRAP_FEATURE_ARGS=()
if [[ "$INCLUDE_TRAP_FEATURES" == "1" ]]; then
  TRAP_FEATURE_ARGS+=(--include-trap-features)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_representation_probe.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --probe-seeds "$PROBE_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --probe-ridge "$PROBE_RIDGE" \
  "${TRAP_FEATURE_ARGS[@]}" \
  --include-ridge \
  --include-oracle \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
