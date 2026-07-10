#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-gate_threshold_diagnostics_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:120}"
PROBE_SEEDS="${PROBE_SEEDS:-0:120}"
TEST_SEEDS="${TEST_SEEDS:-120:180}"
EPOCHS="${EPOCHS:-30}"
BATCH_SIZE="${BATCH_SIZE:-768}"
DEVICE="${DEVICE:-cuda}"
FALSE_THRESHOLDS="${FALSE_THRESHOLDS:-0.10,0.15,0.20,0.30,0.50}"
GATE_THRESHOLDS="${GATE_THRESHOLDS:-0.25,0.50,0.75}"
INCLUDE_TRAP_FEATURES="${INCLUDE_TRAP_FEATURES:-0}"

TRAP_FEATURE_ARGS=()
if [[ "$INCLUDE_TRAP_FEATURES" == "1" ]]; then
  TRAP_FEATURE_ARGS+=(--include-trap-features)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_gate_threshold_diagnostics.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --probe-seeds "$PROBE_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --false-thresholds "$FALSE_THRESHOLDS" \
  --gate-thresholds "$GATE_THRESHOLDS" \
  "${TRAP_FEATURE_ARGS[@]}" \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
