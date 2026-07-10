# Reproduction Log

> Last updated: 2026-07-01  
> Purpose: record commands, server runs, downloads, and artifact generation.

---

## 2026-07-01: Blueprint Rewrite and Literature Base

Local workspace:

```text
D:\AAAI_3
```

Actions:

```text
1. Rewrote `idea_blueprint.md` around "A Forecast Is Not an Intervention".
2. Created `papers/` with paper index, literature review, BibTeX, and PDFs.
3. Downloaded open-access PDFs for core TSFM, causal time-series, counterfactual, and active design papers.
4. Created project workflow scaffold: README, experiment manual, next steps, report, fix plan, theory notes, claim map, adversarial review.
```

Notes:

```text
TCDF PDF download from MDPI returned 403; paper URL is retained in paper_index.csv.
No experimental code or server run has been executed yet.
```

---

## Pending Server Bootstrap

AAAI_3 server directories were created and the lightweight experiment scaffold
was synced on 2026-07-01.

4090 path:

```text
/home/ccj/workspace_1/aaai_3
```

A40 path:

```text
/workspace/thymic_project/paper/aaai_3
```

Commands:

```powershell
powershell -ExecutionPolicy Bypass -File .\push.ps1 -Target 4090
powershell -ExecutionPolicy Bypass -File .\push.ps1 -Target a40
```

Synced:

```text
src/
scripts/
configs/
papers/paper_index.csv
papers/references.bib
```

Not synced:

```text
root Markdown workflow files
paper drafts
papers/pdfs/
```

---

## 2026-07-01: Minimal Figure 1 4090 Run

Local smoke:

```powershell
python .\src\evaluate_fig1.py --run-id fig1_minimal_local_fast --seeds 0:3 --no-mlp --include-oracle --out-dir .\outputs --asset-dir .\analysis\paper_assets
python .\src\evaluate_fig1.py --run-id fig1_minimal_local_mlp_v1 --seeds 0:5 --include-oracle --out-dir .\outputs --asset-dir .\analysis\paper_assets
```

Server setup:

```powershell
powershell -ExecutionPolicy Bypass -File .\push.ps1 -Target 4090
```

4090 environment:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda create -n aaai3 python=3.10 -y
conda activate aaai3
pip install -q numpy pandas scipy scikit-learn matplotlib tqdm pyyaml
```

4090 run:

```bash
cd /home/ccj/workspace_1/aaai_3
chmod +x scripts/run_fig1_minimal_4090.sh
RUN_ID=fig1_minimal_4090_20260701_server nohup scripts/run_fig1_minimal_4090.sh > outputs/driver_fig1_minimal_4090_20260701_server.log 2>&1 &
```

Pull:

```powershell
powershell -ExecutionPolicy Bypass -File .\pull_outputs.ps1 -Target 4090
python .\src\summarize_results.py .\outputs\fig1_minimal_4090_20260701_server_server.json --md-path .\outputs\fig1_minimal_4090_20260701_server_server.md --fig-path .\analysis\paper_assets\fig1_minimal_4090_20260701_server_scatter.png
```

Result:

```text
Rows: 1000
High-F/low-I trajectory examples: 57
High-F/high-effect-error examples: 183
Non-oracle false-claim rates:
  delayed_effect ridge_var_lag12: 1.000
  delayed_effect ridge_var_lag4: 0.975
  proxy_variable ridge_var_lag12: 0.800
  regime_switch all non-oracle: 1.000
  common_driver mlp_lag12: 0.575
```

---

## 2026-07-01: Chronos Tiny TSFM Wrapper

4090 issue:

```text
Initial pip installed torch 2.12.1+cu130, which was incompatible with the server
driver and made CUDA unavailable. Reinstalled torch 2.6.0+cu124.
```

Commands:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
pip install -q torch accelerate transformers chronos-forecasting
pip install -q --force-reinstall torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
```

HuggingFace access:

```text
4090 cannot reach huggingface.co directly. Downloaded amazon/chronos-t5-tiny
locally to external/hf/amazon_chronos-t5-tiny and copied it to:
/home/ccj/workspace_1/aaai_3/external/hf/amazon_chronos-t5-tiny
```

Local download:

```powershell
python - <<PY
from huggingface_hub import snapshot_download
snapshot_download('amazon/chronos-t5-tiny', local_dir='external/hf/amazon_chronos-t5-tiny')
PY
```

Server smoke:

```bash
cd /home/ccj/workspace_1/aaai_3/src
CUDA_VISIBLE_DEVICES=0 python evaluate_tsfm_fig1.py \
  --run-id fig1_tsfm_chronos_tiny_gpu_smoke_4090_server \
  --seeds 0:1 --traps delayed_effect --horizon 8 \
  --chronos-model ../external/hf/amazon_chronos-t5-tiny \
  --chronos-device auto --chronos-samples 1 \
  --include-ridge --include-oracle \
  --out-dir ../outputs --asset-dir ../analysis/paper_assets
```

P0 run:

```bash
CUDA_VISIBLE_DEVICES=0 python evaluate_tsfm_fig1.py \
  --run-id fig1_tsfm_chronos_tiny_4090_20260701_server \
  --seeds 0:10 --horizon 12 \
  --chronos-model ../external/hf/amazon_chronos-t5-tiny \
  --chronos-device auto --chronos-samples 5 \
  --include-ridge --include-oracle \
  --out-dir ../outputs --asset-dir ../analysis/paper_assets
```

Result:

```text
Rows: 150
Chronos tiny false-claim rates:
  delayed_effect: 0.800
  regime_switch: 1.000
  proxy_variable: 0.100
  common_driver: 0.000
  seasonal_confounding: 0.000
```

Chronos h24 expansion:

```bash
CUDA_VISIBLE_DEVICES=0 python evaluate_tsfm_fig1.py \
  --run-id fig1_tsfm_chronos_tiny_h24_4090_20260701_server \
  --seeds 0:40 --horizon 24 \
  --chronos-model ../external/hf/amazon_chronos-t5-tiny \
  --chronos-device auto --chronos-samples 5 \
  --include-ridge --include-oracle \
  --out-dir ../outputs --asset-dir ../analysis/paper_assets
```

Optimization note:

```text
The first h24 attempt was too slow because Chronos was called once per variable.
Updated `tsfm_wrappers.py` to batch variables in a single pipeline.predict call.
After batching, a 2-seed h24 smoke took about 23 seconds and the 40-seed h24
run completed successfully.
```

Result:

```text
Rows: 600
Chronos tiny h24 overall:
  ForecastError 0.6626
  InterventionError 2.4650
  EffectError 2.0023
  FalseClaimRate 0.255
Regime-switch Chronos false-claim rate: 1.000
```

---

## 2026-07-01: A40 Environment Smoke

Issue:

```text
A40 default PATH had no `python`.
```

Fix:

```bash
cd /workspace/thymic_project/paper/aaai_3
/root/miniconda3/envs/thymic_baseline/bin/python -m venv .venv
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q numpy pandas scipy scikit-learn matplotlib tqdm pyyaml
RUN_ID=fig1_minimal_a40_smoke_20260701_server scripts/run_fig1_minimal_a40_smoke.sh
```

Result:

```text
outputs/fig1_minimal_a40_smoke_20260701_server_server.json
outputs/fig1_minimal_a40_smoke_20260701_server_server.md
```

---

## 2026-07-01: Trap Sweep 4090

Command:

```bash
cd /home/ccj/workspace_1/aaai_3
BASE_RUN_ID=trap_sweep_4090_20260701_server nohup scripts/run_trap_sweep_4090.sh > outputs/driver_trap_sweep_4090_20260701_server.log 2>&1 &
```

Sweep:

```text
seeds: 0..99
horizon: 12, 24, 48
noise_scale: 0.04, 0.08, 0.12
configs: 9
```

Pull and summarize:

```powershell
scp ccj@10.10.217.244:/home/ccj/workspace_1/aaai_3/outputs/trap_sweep_4090_20260701_server_*_server.json .\outputs\
scp ccj@10.10.217.244:/home/ccj/workspace_1/aaai_3/outputs/trap_sweep_4090_20260701_server_*_server.md .\outputs\
python .\scripts\summarize_trap_sweep.py --pattern "outputs/trap_sweep_4090_20260701_server_*_server.json" --out .\analysis\paper_assets\table_trap_sweep_summary.csv
```

Result:

```text
Stable primary families:
  regime_switch
  delayed_effect

Stable effect-level false-claim families:
  common_driver
  proxy_variable

Boundary family:
  seasonal_confounding
```

---

## 2026-07-01: Canonical Assets and Representation-Probe Smoke

Canonical asset copies:

```powershell
analysis/paper_assets/figure1_forecast_intervention_gap.png
analysis/paper_assets/table_fig1_minimal_by_model.csv
analysis/paper_assets/table_fig1_minimal_by_trap_model.csv
analysis/paper_assets/table_fig1_chronos_by_trap_model.csv
```

New code:

```text
src/evaluate_representation_probe.py
scripts/run_representation_probe_4090.sh
```

Local smoke:

```powershell
python .\src\evaluate_representation_probe.py --run-id representation_probe_local_smoke --train-seeds 0:2 --probe-seeds 0:2 --test-seeds 2:3 --epochs 1 --batch-size 128 --hidden 16 --levels 2 --device auto --include-ridge --include-oracle --out-dir .\outputs --asset-dir .\analysis\paper_assets
```

Result:

```text
outputs/representation_probe_local_smoke.json
outputs/representation_probe_local_smoke.md
analysis/paper_assets/representation_probe_local_smoke_scatter.png
Final next-step MSE: 0.955422
Probe examples: 10
```

4090 smoke:

```bash
cd /home/ccj/workspace_1/aaai_3
RUN_ID=representation_probe_smoke_4090_server TRAIN_SEEDS=0:4 PROBE_SEEDS=0:4 TEST_SEEDS=4:6 EPOCHS=2 BATCH_SIZE=256 DEVICE=cuda bash scripts/run_representation_probe_4090.sh
```

4090 main run:

```bash
cd /home/ccj/workspace_1/aaai_3
RUN_ID=representation_probe_4090_20260701_server TRAIN_SEEDS=0:80 PROBE_SEEDS=0:80 TEST_SEEDS=80:120 EPOCHS=35 BATCH_SIZE=512 DEVICE=cuda bash scripts/run_representation_probe_4090.sh
```

Main result:

```text
tcn_direct: ForecastError 0.6407, InterventionError 2.3987, EffectError 1.9791, FalseClaimRate 0.435
tcn_probe_ridge: ForecastError 0.6407, InterventionError 1.3988, EffectError 0.8800, FalseClaimRate 0.540
```

4090 ablations:

```bash
RUN_ID=representation_probe_trapfeat_4090_20260701_server INCLUDE_TRAP_FEATURES=1 bash scripts/run_representation_probe_4090.sh
RUN_ID=representation_probe_trapfeat_ridge1_4090_20260701_server INCLUDE_TRAP_FEATURES=1 PROBE_RIDGE=1 bash scripts/run_representation_probe_4090.sh
RUN_ID=representation_probe_trapfeat_ridge10_4090_20260701_server INCLUDE_TRAP_FEATURES=1 PROBE_RIDGE=10 bash scripts/run_representation_probe_4090.sh
RUN_ID=representation_probe_ridge10_4090_20260701_server PROBE_RIDGE=10 bash scripts/run_representation_probe_4090.sh
```

Ablation result:

```text
Best diagnostic setting: trap features + ridge=10.
FalseClaimRate: 0.405
InterventionError: 0.9885
EffectError: 0.5769

Residual risk:
common_driver and proxy_variable remain high-false-claim families, so the next
method step needs active calibration / zero-effect detection.
```

---

## 2026-07-01: ACST Budget and Exposure Curves

New code:

```text
src/evaluate_acst_budget.py
scripts/run_acst_budget_4090.sh
```

Server smoke:

```bash
cd /home/ccj/workspace_1/aaai_3
RUN_ID=acst_budget_smoke_4090_server TRAIN_SEEDS=0:4 POOL_SEEDS=0:4 TEST_SEEDS=4:6 EPOCHS=2 BATCH_SIZE=256 DEVICE=cuda BUDGETS=0,2,4 STRATEGIES=random,forecast_error,effect_claim,acst RANDOM_REPEATS=1 bash scripts/run_acst_budget_4090.sh
```

Final exposure run:

```bash
RUN_ID=acst_budget_v4_exposure_4090_20260701_server \
TRAIN_SEEDS=0:80 POOL_SEEDS=0:80 TEST_SEEDS=80:120 \
EPOCHS=35 BATCH_SIZE=512 DEVICE=cuda PROBE_RIDGE=10 \
BUDGETS=0,5,10,20,40,80,160,320 \
STRATEGIES=random,effect_claim,acst,acst_diverse,acst_contrast \
RANDOM_REPEATS=3 \
bash scripts/run_acst_budget_4090.sh
```

Canonical assets:

```text
analysis/paper_assets/table_active_exposure_curve.csv
analysis/paper_assets/table_active_exposure_by_trap.csv
analysis/paper_assets/table_active_probe_repair_curve.csv
analysis/paper_assets/table_active_probe_repair_by_trap.csv
analysis/paper_assets/figure_active_stress_test_exposure_curve.png
analysis/paper_assets/figure_active_probe_repair_curve.png
```

Result:

```text
Exposure is positive:
  random selected false-claim rate:
    B=20: 0.483
    B=40: 0.317
    B=80: 0.408
  acst selected false-claim rate:
    B=20: 0.900
    B=40: 0.825
    B=80: 0.762
  acst_diverse selected false-claim rate:
    B=20: 0.900
    B=40: 0.925
    B=80: 0.925

Repair is not yet positive:
  random B=160 false-claim rate: 0.420
  acst B=160 false-claim rate: 0.520
  acst_diverse B=160 false-claim rate: 0.625
```

Gated repair run:

```bash
RUN_ID=acst_budget_v5_gated_soft_4090_20260701_server \
TRAIN_SEEDS=0:80 POOL_SEEDS=0:80 TEST_SEEDS=80:120 \
EPOCHS=35 BATCH_SIZE=512 DEVICE=cuda PROBE_RIDGE=10 \
PROBE_TYPE=gated GATE_MODE=soft \
BUDGETS=0,5,10,20,40,80,160,320 \
STRATEGIES=random,acst,acst_diverse,acst_contrast \
RANDOM_REPEATS=3 \
bash scripts/run_acst_budget_4090.sh
```

Gated repair result:

```text
direct TCN false-claim rate: 0.435

random:
  B=20: false 0.025, InterventionError 1.0022, EffectError 0.5000
  B=160: false 0.000, InterventionError 0.9602, EffectError 0.4159

acst_diverse:
  B=20: false 0.015, InterventionError 0.9703, EffectError 0.4221
  B=160: false 0.000, InterventionError 0.9195, EffectError 0.3815

acst_contrast:
  B=40: false 0.000, InterventionError 0.9425, EffectError 0.4289

Interpretation:
  ungated repair overfits active labels
  gated repair suppresses zero-effect false claims
  random remains strong, but active-diverse/contrast are competitive or better
  at several budgets
```

---

## 2026-07-01: Competitor Hook

New code:

```text
src/evaluate_competitor_hooks.py
```

Local smoke:

```powershell
python .\src\evaluate_competitor_hooks.py --run-id competitor_hook_local_20260701 --seeds 0:100 --out-dir .\outputs --asset-dir .\analysis\paper_assets
```

4090 run:

```bash
cd /home/ccj/workspace_1/aaai_3/src
source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
python evaluate_competitor_hooks.py --run-id competitor_hook_4090_20260701_server --seeds 0:100 --out-dir ../outputs --asset-dir ../analysis/paper_assets
cp ../outputs/competitor_hook_4090_20260701_server.json ../outputs/competitor_hook_4090_20260701_server_server.json
cp ../outputs/competitor_hook_4090_20260701_server.md ../outputs/competitor_hook_4090_20260701_server_server.md
```

Result:

```text
contemporaneous_corr false-edge rate: 0.600
lagged_corr false-edge rate: 0.600
granger_var_coef false-edge rate: 0.464
oracle_graph false-edge rate: 0.000

High false-edge traps:
  common_driver
  proxy_variable
  seasonal_confounding

Purpose:
  This is a lightweight graph-claim hook. It separates observational edge
  discovery from intervention-effect and counterfactual-trajectory fidelity.
```

PCMCI package integration:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
pip install -q statsmodels tigramite

cd /home/ccj/workspace_1/aaai_3/src
python evaluate_competitor_hooks.py --run-id competitor_pcmci_4090_20260701_server --seeds 0:100 --include-pcmci --out-dir ../outputs --asset-dir ../analysis/paper_assets
cp ../outputs/competitor_pcmci_4090_20260701_server.json ../outputs/competitor_pcmci_4090_20260701_server_server.json
cp ../outputs/competitor_pcmci_4090_20260701_server.md ../outputs/competitor_pcmci_4090_20260701_server_server.md
```

PCMCI result:

```text
pcmci_parcorr:
  false-edge rate: 0.268
  missed-true-edge rate: 0.000
  correct rate: 0.732

trap false-edge rates:
  common_driver: 0.390
  proxy_variable: 0.450
  seasonal_confounding: 0.500
```

DYNOTEARS package integration:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
pip install -q causalnex

cd /home/ccj/workspace_1/aaai_3/src
python evaluate_competitor_hooks.py --run-id competitor_pcmci_dynotears_4090_20260701_server --seeds 0:100 --include-pcmci --include-dynotears --out-dir ../outputs --asset-dir ../analysis/paper_assets
cp ../outputs/competitor_pcmci_dynotears_4090_20260701_server.json ../outputs/competitor_pcmci_dynotears_4090_20260701_server_server.json
cp ../outputs/competitor_pcmci_dynotears_4090_20260701_server.md ../outputs/competitor_pcmci_dynotears_4090_20260701_server_server.md
```

Dependency note:

```bash
# causalnex installs pandas<2, which conflicts with Chronos.
pip install -q 'pandas>=2,<4'
```

Post-fix import check:

```text
pandas 2.3.3
causalnex 0.12.1 dynotears import ok
chronos import ok
```

DYNOTEARS result:

```text
dynotears:
  false-edge rate: 0.006
  missed-true-edge rate: 0.040
  correct rate: 0.954

trap readout:
  common_driver false-edge: 0.020
  proxy_variable false-edge: 0.010
  seasonal_confounding false-edge: 0.000
  delayed_effect missed-true-edge: 0.200
  regime_switch missed-true-edge: 0.000
```

---

## 2026-07-01: Gated Repair Robustness Sweep

New code:

```text
scripts/run_gated_repair_sweep_4090.sh
scripts/summarize_acst_sweep.py
```

4090 run:

```bash
cd /home/ccj/workspace_1/aaai_3
BASE_RUN_ID=gated_repair_sweep_4090_20260701_server \
TRAIN_SEEDS=0:80 POOL_SEEDS=0:80 TEST_SEEDS=80:120 \
EPOCHS=35 BATCH_SIZE=512 DEVICE=cuda \
BUDGETS=0,20,40,80,160 \
STRATEGIES=random,acst_diverse,acst_contrast \
RANDOM_REPEATS=3 \
bash scripts/run_gated_repair_sweep_4090.sh
```

Local summary:

```powershell
python .\scripts\summarize_acst_sweep.py --pattern "outputs/gated_repair_sweep_4090_20260701_server_*_server.json" --out .\analysis\paper_assets\table_gated_repair_sweep.csv --by-trap-out .\analysis\paper_assets\table_gated_repair_sweep_by_trap.csv
```

Result:

```text
9 configs:
  horizons 12, 24, 48
  noise_scale 0.04, 0.08, 0.12

Mean false-claim rate across configs:
  random B=80: 0.0357
  acst_diverse B=80: 0.0367
  acst_contrast B=160: 0.0228

Mean InterventionError:
  random B=80: 0.9835
  acst_diverse B=80: 0.9581
  acst_contrast B=160: 0.9517

Boundary:
  delayed_effect has the highest residual false-claim instability, especially
  in short-horizon / low-noise settings.
```
