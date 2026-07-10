#!/usr/bin/env bash
set -euo pipefail

BASE_RUN_ID="${BASE_RUN_ID:-gated_repair_sweep_4090_$(date +%Y%m%d_%H%M%S)_server}"
ROOT="${ROOT:-/home/ccj/workspace_1/aaai_3}"
TRAIN_SEEDS="${TRAIN_SEEDS:-0:80}"
POOL_SEEDS="${POOL_SEEDS:-0:80}"
TEST_SEEDS="${TEST_SEEDS:-80:120}"
EPOCHS="${EPOCHS:-35}"
BATCH_SIZE="${BATCH_SIZE:-512}"
DEVICE="${DEVICE:-cuda}"
BUDGETS="${BUDGETS:-0,20,40,80,160}"
STRATEGIES="${STRATEGIES:-random,acst_diverse,acst_contrast}"
RANDOM_REPEATS="${RANDOM_REPEATS:-3}"

source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd "$ROOT/src"

for horizon in 12 24 48; do
  for noise in 0.04 0.08 0.12; do
    noise_tag="${noise/./p}"
    run_id="${BASE_RUN_ID}_h${horizon}_noise${noise_tag}"
    python evaluate_acst_budget.py \
      --run-id "$run_id" \
      --train-seeds "$TRAIN_SEEDS" \
      --pool-seeds "$POOL_SEEDS" \
      --test-seeds "$TEST_SEEDS" \
      --horizon "$horizon" \
      --noise-scale "$noise" \
      --epochs "$EPOCHS" \
      --batch-size "$BATCH_SIZE" \
      --device "$DEVICE" \
      --probe-ridge 10 \
      --probe-type gated \
      --gate-mode soft \
      --budgets "$BUDGETS" \
      --strategies "$STRATEGIES" \
      --random-repeats "$RANDOM_REPEATS" \
      --out-dir ../outputs \
      --asset-dir ../analysis/paper_assets \
      > "../outputs/log_${run_id}.txt" 2>&1
    cp "../outputs/${run_id}.json" "../outputs/${run_id}_server.json"
    cp "../outputs/${run_id}.md" "../outputs/${run_id}_server.md"
  done
done
