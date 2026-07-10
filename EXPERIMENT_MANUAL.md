# Experiment Manual

> Last updated: 2026-07-01  
> Project: AAAI_3 / A Forecast Is Not an Intervention  
> Purpose: restore local/server context quickly after a new conversation or context loss.

---

## 1. Role Split

```text
Local Windows:
  code editing, paper writing, literature management, smoke tests, table/figure QA

4090 server:
  multi-seed FI-Bench runs, TSFM inference sweeps, ACST budget curves

A40 server:
  heavier TSFM backbones, long-horizon counterfactual rollouts, large ablations
```

Paper-facing numbers may only come from:

```text
outputs/*_server.json
outputs/*_server.md
analysis/paper_assets/*
experiment_report.md canonical tables
```

Local outputs are smoke tests unless explicitly rerun on server and recorded.

---

## 2. Local Windows Context

Workspace:

```text
D:\AAAI_3
```

Recommended local layout:

```text
src/                 experiment code
scripts/             launch and summary scripts
configs/             frozen configs
outputs/             local smoke outputs and downloaded server outputs
analysis/            paper assets and audits
papers/              literature
```

Python environment is not frozen yet. First local implementation should use a
minimal dependency stack:

```text
numpy
pandas
scipy
scikit-learn
matplotlib
torch
tqdm
pyyaml
```

Heavy TSFM libraries should be added only when the minimal FI-Bench Figure 1
gate is working with simple forecasters.

---

## 3. Server Context

### 3.1 4090 Server

| Item | Value |
|---|---|
| SSH | `ssh ccj@10.10.217.244` |
| GPUs | 8 x RTX 4090 |
| Intended project path | `/home/ccj/workspace_1/aaai_3/` |
| Intended conda env | `aaai3` |
| Main use | multi-seed FI-Bench, TSFM sweeps, ACST budget curves |

Bootstrap if project/env does not exist:

```bash
mkdir -p /home/ccj/workspace_1/aaai_3/{src,scripts,configs,outputs,analysis/paper_assets,data,external}
source ~/miniconda3/etc/profile.d/conda.sh
conda create -n aaai3 python=3.10 -y
conda activate aaai3
pip install numpy pandas scipy scikit-learn matplotlib tqdm pyyaml torch
```

Standard run:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate aaai3
cd /home/ccj/workspace_1/aaai_3/src
CUDA_VISIBLE_DEVICES=0 python <script>.py --config ../configs/<config>.yaml \
  > ../outputs/log_<run_id>.txt 2>&1 &
```

GPU check:

```bash
nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv,noheader
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
```

### 3.2 A40 Server

| Item | Value |
|---|---|
| SSH | `ssh -p 10008 root@10.91.11.250` |
| GPUs | 2 x NVIDIA A40 |
| Intended project path | `/workspace/thymic_project/paper/aaai_3/` |
| Intended env | `aaai3` or project-local `.venv` |
| Main use | heavier models, long horizon, large ablation |

Bootstrap if project/env does not exist:

```bash
mkdir -p /workspace/thymic_project/paper/aaai_3/{src,scripts,configs,outputs,analysis/paper_assets,data,external}
cd /workspace/thymic_project/paper/aaai_3
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install numpy pandas scipy scikit-learn matplotlib tqdm pyyaml torch
```

Standard run:

```bash
cd /workspace/thymic_project/paper/aaai_3/src
../.venv/bin/python <script>.py --config ../configs/<config>.yaml \
  > ../outputs/log_<run_id>.txt 2>&1 &
```

---

## 4. Run Naming

Use stable run IDs:

```text
fig1_minimal_local_YYYYMMDD
fig1_minimal_4090_YYYYMMDD
trap_sweep_4090_YYYYMMDD
tsfm_chronos_4090_YYYYMMDD
acst_budget_4090_YYYYMMDD
competitor_lcm_4090_YYYYMMDD
```

Every completed run needs:

```text
outputs/<run_id>_server.json
outputs/<run_id>_server.md
outputs/log_<run_id>.txt
analysis/reproduction_log.md entry
experiment_report.md entry if paper-facing
```

---

## 5. Sync Policy

Server directories are experiment runners only. Sync code and configs, not paper drafts.

Sync to server:

```text
src/
scripts/
configs/
papers/paper_index.csv
papers/references.bib
```

Do not sync by default:

```text
papers/pdfs/
idea_blueprint.md
root Markdown workflow files
aaai2027/ future paper drafts
large raw outputs
```

Downloaded server results should be placed under:

```text
outputs/
analysis/paper_assets/
```

---

## 6. First Gate Protocol

The first official experiment is not TSFM-heavy. It is the minimal phenomenon test:

```text
Can we create FI-Bench trap families where simple/high-capacity forecasters
achieve low ForecastError but high InterventionError?
```

Minimal families:

```text
common-driver trap
proxy-variable trap
delayed-effect trap
regime-switch trap
seasonal-confounding trap
```

Minimal baselines:

```text
naive persistence
linear VAR
small MLP/Transformer forecaster
oracle SCM counterfactual
```

Acceptance criterion:

```text
At least three trap families show a stable high-F/low-I region across seeds.
```

If this fails, do not start TSFM integration.
