# N25 Upper-Bound Push Review Record

Date: 2026-07-09

## Reviewer-Facing Additions

### C18. ACST-frontier exposure/repair separation

Evidence:

```text
outputs/acst_frontier_4090_20260709_server_server.json
outputs/acst_frontier_4090_20260709_server_server.md
analysis/paper_assets/table_acst_frontier_4090_20260709_server_curve.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_exposure_curve.csv
```

Supported claim:

```text
ACST-frontier is a stronger exposure selector: selected false-claim rates are
1.000/1.000/1.000/0.975 for budgets 5/10/20/40 versus random
0.467/0.433/0.483/0.317.
```

Reviewer boundary:

```text
Do not claim ACST-frontier is a universally better repair selector. Its
budget-20 repair false-claim rate is 0.585, while ACST-diverse is 0.015 and
random is 0.025. The correct novelty angle is exposure/repair separation.
```

### C19. Edited-context rollout ablation

Evidence:

```text
outputs/rollout_ablation_4090_20260709_server_server.json
outputs/rollout_ablation_4090_20260709_server_server.md
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_summary.csv
```

Supported claim:

```text
The forecast-intervention gap is not tied to one hard final-value edit.
Final-edit false rates range from 0.263 to 0.813 as edit alpha increases from
0.25 to 1.0, and persistent target override yields false rates 0.933-0.950.
```

Reviewer boundary:

```text
The no-edit row is not a success baseline; it mainly misses intervention
effects while keeping do-error and effect error large.
```

### C20. Moirai multivariate pretrained TSFM

Completed:

```text
src/tsfm_wrappers.py: MoiraiMultivariateForecaster
src/evaluate_tsfm_fig1.py: --include-moirai and --skip-chronos
scripts/run_tsfm_moirai_4090.sh
HF_ENDPOINT=https://hf-mirror.com
```

Evidence:

```text
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.json
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.md
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_trap_model.csv
```

Supported claim:

```text
Moirai R-small provides a true multivariate pretrained TSFM readout at the
40-seed parity scale. Average forecast/do/effect/false are
0.873/2.683/1.986/0.200. The strongest paper-facing signal is regime_switch:
forecast error 0.938, do-error 9.826, and false-claim rate 1.000.
```

Reviewer boundary:

```text
Do not claim Moirai dominates forecasting baselines on FI-Bench. Ridge VAR has
lower average forecast error in this run. The claim is model-class coverage and
forecast-intervention separation, especially on unseen regime mechanisms.
```

## Final Checks

```text
python -m py_compile src/tsfm_wrappers.py src/evaluate_tsfm_fig1.py \
  src/evaluate_acst_budget.py src/evaluate_acst_sensitivity.py \
  src/evaluate_rollout_ablation.py
pdflatex paper.tex
pdflatex ReproducibilityChecklist.tex
paper.pdf pages: 8
paper.pdf page 8 first line: References
paper.log: no citation, undefined, rerun, label, or overfull warnings
server process check: no running evaluate_* or pip install uni2ts processes
```
