# Scripts Plan

This folder is for launch and summarization scripts.

Planned scripts:

```text
run_fig1_minimal_4090.sh
run_trap_sweep_4090.sh
run_tsfm_chronos_4090.sh
run_acst_budget_4090.sh
summarize_fig1_outputs.py
summarize_budget_outputs.py
make_paper_assets.py
```

All scripts should write logs under:

```text
outputs/log_<run_id>.txt
```

and summaries under:

```text
outputs/<run_id>_server.json
outputs/<run_id>_server.md
analysis/paper_assets/
```
