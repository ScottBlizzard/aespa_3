#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${RUN_ID:-acst_sensitivity_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"

TRAIN_SEEDS="${TRAIN_SEEDS:-0:80}"
POOL_SEEDS="${POOL_SEEDS:-0:80}"
TEST_SEEDS="${TEST_SEEDS:-80:120}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-512}"
DEVICE="${DEVICE:-cuda}"
PROBE_RIDGE="${PROBE_RIDGE:-10}"
PROBE_TYPE="${PROBE_TYPE:-gated}"
GATE_THRESHOLD="${GATE_THRESHOLD:-0.50}"
GATE_MODE="${GATE_MODE:-soft}"
BUDGETS="${BUDGETS:-0,5,10,20,40,80,160}"
STRATEGIES="${STRATEGIES:-random,acst,acst_diverse,acst_frontier,acst_contrast}"
EPSILON_VALUES="${EPSILON_VALUES:-0.01,0.05,0.10,0.20}"
DIVERSE_RISK_WEIGHTS="${DIVERSE_RISK_WEIGHTS:-0.35,0.55,0.75}"
RANDOM_REPEATS="${RANDOM_REPEATS:-3}"
INCLUDE_TRAP_FEATURES="${INCLUDE_TRAP_FEATURES:-0}"

TRAP_FEATURE_ARGS=()
if [[ "$INCLUDE_TRAP_FEATURES" == "1" ]]; then
  TRAP_FEATURE_ARGS+=(--include-trap-features)
fi

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

python evaluate_acst_sensitivity.py \
  --run-id "$RUN_ID" \
  --train-seeds "$TRAIN_SEEDS" \
  --pool-seeds "$POOL_SEEDS" \
  --test-seeds "$TEST_SEEDS" \
  --epochs "$EPOCHS" \
  --batch-size "$BATCH_SIZE" \
  --device "$DEVICE" \
  --probe-ridge "$PROBE_RIDGE" \
  --probe-type "$PROBE_TYPE" \
  --gate-threshold "$GATE_THRESHOLD" \
  --gate-mode "$GATE_MODE" \
  --budgets "$BUDGETS" \
  --strategies "$STRATEGIES" \
  --epsilon-values "$EPSILON_VALUES" \
  --diverse-risk-weights "$DIVERSE_RISK_WEIGHTS" \
  --random-repeats "$RANDOM_REPEATS" \
  "${TRAP_FEATURE_ARGS[@]}" \
  --out-dir ../outputs \
  --asset-dir ../analysis/paper_assets \
  > "../outputs/log_${RUN_ID}.txt" 2>&1

cp "../outputs/${RUN_ID}.json" "../outputs/${RUN_ID}_server.json"
cp "../outputs/${RUN_ID}.md" "../outputs/${RUN_ID}_server.md"
