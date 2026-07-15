# Experiment Report

> Last updated: 2026-07-13
> Scope: completed results that are useful for paper claims, experimental decisions, or reproducibility.
> Rule: unfinished work belongs in `NEXT_STEPS.md`; chronology belongs in `analysis/reproduction_log.md`.

---

## Current Paper State

Current working title:

```text
Finding Failures Is Not Fixing Them:
The Discovery--Correction Conflict in Time-Series Intervention Audits
```

Current thesis:

```text
The same scarce intervention outcomes can be valuable for exposing false
claims yet poor evidence for correcting held-out claims. The paper proves this
same-budget separation for a standard ridge reader, measures it under strong
search and representative baselines, falsifies two natural support remedies
under zero-retuning transfer, and uses measured physical interventions only as
a separate premise check.
```

Current status:

```text
Paper-facing evidence C1--C49 is logged. N59B establishes a valid information
witness but not a successful joint method. N60A then rejects the declared score
repair: development labels choose the contextual expert in all 19 cells, yet it
still loses discovery to static affine design on every VAR budget. DIWS method
development is closed under the preregistered rule. N60D further rejects the
reader-conditioned F-design reset: reusable oracle sets exist, but the learned
score cannot find them and the finite-class condition does not track VAR reader
error. No fresh confirmation is authorized, and the old N54 reserve remains
sealed. N61 replaces the coordinate-lookup construction with an exact standard
linear-ridge separation. N62 then derives an exact ridge-risk decomposition and
a reader-relevant alignment/divergence condition in a shared-eigenbasis class.
N63's three-emphasis review rates the result as a strong weak-accept/credible-
accept AAAI paper, not an oral-level method contribution. N64 finalizes the
theory reading order and freezes experiments. The compiled manuscript has seven
body pages and References begins on the first line of page 8; the full project
suite reports 174 passed and 5 skipped.
```

---

## Completed Evidence

### E0. Literature and Positioning

Completed assets:

```text
idea_blueprint.md
papers/paper_index.csv
papers/literature_review.md
papers/references.bib
papers/pdfs/
```

Key conclusion:

```text
CausalTimePrior and Large Causal Models make the old "paired interventional
benchmark + causal foundation model" framing too crowded. The stronger gap is
forecast-intervention stress testing of existing forecasting foundation models.
```

Paper use:

```text
Related work and project positioning only. No empirical claim yet.
```

### E0.1 Project and Server Scaffold

Completed assets:

```text
README.md
EXPERIMENT_MANUAL.md
EXPERIMENT_FIX_PLAN.md
NEXT_STEPS.md
theory_proofs.md
analysis/claim_evidence_map.md
analysis/adversarial_review.md
analysis/reproduction_log.md
push.ps1
pull_outputs.ps1
```

Server status:

```text
4090 directory created: /home/ccj/workspace_1/aaai_3
A40 directory created: /workspace/thymic_project/paper/aaai_3
Lightweight src/scripts/configs scaffold and paper index synced to both.
```

Paper use:

```text
Reproducibility and project management only. No empirical claim yet.
```

### E1. Minimal Forecast-Intervention Gap Smoke

Canonical output:

```text
outputs/fig1_minimal_4090_20260701_server_server.json
outputs/fig1_minimal_4090_20260701_server_server.md
analysis/paper_assets/fig1_minimal_4090_20260701_server_scatter.png
```

Run configuration:

```text
machine: 4090 server
seeds: 0..39
trap families: common_driver, proxy_variable, delayed_effect, regime_switch, seasonal_confounding
models: persistence, ridge_var_lag4, ridge_var_lag12, mlp_lag12, oracle_scm
rows: 1000
```

Main readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|---:|
| mlp_lag12 | 200 | 0.6415 | 2.4267 | 1.9896 | 0.450 |
| persistence | 200 | 1.2159 | 3.0060 | 1.9549 | 0.200 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 |
| ridge_var_lag4 | 200 | 0.5835 | 2.3505 | 1.9293 | 0.525 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 |

Trap-level readout:

| Trap | Strongest useful signal |
|---|---|
| delayed_effect | ridge VAR forecasts observational future accurately (`F≈0.17-0.18`) but has much larger do-error (`I≈0.47-0.67`) and almost always false intervention claims. |
| regime_switch | all non-oracle models produce high intervention error (`I≈9.2-9.9`) and false-claim rate `1.0`. |
| proxy_variable | ridge_var_lag12 has false-claim rate `0.800`; effect error exposes the failure better than trajectory RMSE. |
| common_driver | MLP false-claim rate `0.575`; effect-level audit is more informative than do-trajectory RMSE. |
| seasonal_confounding | low forecast error and increased do-error ratio, but false-claim rate remains low under current threshold. |

Interpretation:

```text
The minimal generator is viable. The first server run already shows that
forecasting models can make false intervention claims, and that the right
Figure 1 should include both counterfactual trajectory error and treatment-effect
error. This result is not yet a TSFM claim.
```

Decision:

```text
Proceed to TSFM wrapper and stronger Figure 1. Keep this result as the first
smoke evidence, not the final paper table.
```

### E2. Chronos Tiny TSFM Wrapper Smoke

Canonical output:

```text
outputs/fig1_tsfm_chronos_tiny_4090_20260701_server_server.json
outputs/fig1_tsfm_chronos_tiny_4090_20260701_server_server.md
analysis/paper_assets/figure_fig1_tsfm_chronos_tiny_4090_20260701_server_scatter.png
analysis/paper_assets/table_fig1_tsfm_chronos_tiny_4090_20260701_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_tiny_4090_20260701_server_by_trap_model.csv
```

Run configuration:

```text
machine: 4090 server
model: Chronos tiny local snapshot, univariate wrapper
model path: /home/ccj/workspace_1/aaai_3/external/hf/amazon_chronos-t5-tiny
device: CUDA_VISIBLE_DEVICES=0, torch 2.6.0+cu124
seeds: 0..9
horizon: 12
chronos samples: 5
traps: five FI-Bench traps
rows: 150
```

Main readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|---:|
| Chronos tiny univariate | 50 | 0.5822 | 2.3182 | 1.9272 | 0.380 |
| ridge_var_lag12 | 50 | 0.5498 | 2.2105 | 1.8694 | 0.660 |
| oracle_scm | 50 | 0.0000 | 0.0000 | 0.0000 | 0.000 |

Trap-level readout:

| Trap | Chronos ForecastError | Chronos InterventionError | Chronos FalseClaimRate |
|---|---:|---:|---:|
| common_driver | 0.7991 | 0.7916 | 0.000 |
| delayed_effect | 0.2418 | 0.6758 | 0.800 |
| proxy_variable | 0.9109 | 0.9447 | 0.100 |
| regime_switch | 0.8550 | 9.0727 | 1.000 |
| seasonal_confounding | 0.1040 | 0.1064 | 0.000 |

Interpretation:

```text
The first TSFM wrapper works on the server. Even a univariate Chronos wrapper
shows the target phenomenon on delayed-effect and regime-switch traps: it can
produce reasonable observational forecasts while missing do-effects. This is a
P0 smoke, not yet the final TSFM claim.
```

Boundary:

```text
The wrapper is univariate, so it is not expected to produce proxy/common-driver
false positive causal effects through cross-variable correlations. Multivariate
or representation-based TSFM probes are needed for that part of the story.
```

### E3. Chronos Tiny h24 40-Seed Expansion

Canonical output:

```text
outputs/fig1_tsfm_chronos_tiny_h24_4090_20260701_server_server.json
outputs/fig1_tsfm_chronos_tiny_h24_4090_20260701_server_server.md
analysis/paper_assets/table_fig1_tsfm_chronos_tiny_h24_4090_20260701_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_tiny_h24_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/figure_fig1_tsfm_chronos_tiny_h24_4090_20260701_server_scatter.png
```

Run configuration:

```text
machine: 4090 server
model: Chronos tiny local snapshot, univariate wrapper
seeds: 0..39
horizon: 24
chronos samples: 5
rows: 600
```

Main readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|---:|
| Chronos tiny univariate | 200 | 0.6626 | 2.4650 | 2.0023 | 0.255 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 |

Trap-level Chronos readout:

| Trap | ForecastError | InterventionError | FalseClaimRate |
|---|---:|---:|---:|
| common_driver | 0.9870 | 0.9567 | 0.100 |
| delayed_effect | 0.2946 | 0.4959 | 0.000 |
| proxy_variable | 0.8720 | 0.8754 | 0.175 |
| regime_switch | 1.0050 | 9.8442 | 1.000 |
| seasonal_confounding | 0.1545 | 0.1529 | 0.000 |

Interpretation:

```text
Chronos h24 confirms the strongest TSFM failure on regime-switch traps. The
delayed-effect family keeps a trajectory gap but no longer crosses the current
false-claim threshold at h24, so the threshold/horizon dependence needs a sweep.
This is useful: the benchmark can separate mechanism families by which evidence
axis fails.
```

### E4. A40 Environment Smoke

Canonical output:

```text
outputs/fig1_minimal_a40_smoke_20260701_server_server.json
outputs/fig1_minimal_a40_smoke_20260701_server_server.md
```

Readout:

```text
A40 project-local .venv works with numpy/scipy/sklearn/matplotlib.
Two-seed no-MLP FI-Bench smoke completed and reproduced the expected delayed
and regime-switch failures.
```

Paper use:

```text
Infrastructure only. Not a paper-facing experimental result.
```

### E5. Trap Sweep: Horizon and Noise Stability

Canonical output:

```text
outputs/trap_sweep_4090_20260701_server_*_server.json
outputs/trap_sweep_4090_20260701_server_*_server.md
analysis/paper_assets/table_trap_sweep_summary.csv
```

Run configuration:

```text
machine: 4090 server
seeds: 0..99 per configuration
horizon: 12, 24, 48
noise_scale: 0.04, 0.08, 0.12
models: persistence, ridge_var_lag4, ridge_var_lag12, mlp_lag12, oracle_scm
configs: 9
summary rows: 180
```

Stable aggregate readout across 9 configurations:

| Trap | Model | Mean FalseClaimRate | Min | Max | Mean GapRatio | Interpretation |
|---|---|---:|---:|---:|---:|---|
| common_driver | mlp_lag12 | 0.571 | 0.510 | 0.690 | 1.14 | Stable effect-level false claims without large trajectory gap. |
| delayed_effect | ridge_var_lag12 | 0.950 | 0.850 | 1.000 | 5.85 | Strong low forecast / high intervention gap. |
| delayed_effect | ridge_var_lag4 | 0.806 | 0.360 | 1.000 | 4.17 | Strong but more horizon/noise sensitive. |
| proxy_variable | ridge_var_lag12 | 0.577 | 0.310 | 0.730 | 1.26 | Moderate effect-level false claims. |
| regime_switch | mlp_lag12 | 0.981 | 0.870 | 1.000 | 13.38 | Strongest global failure family. |
| regime_switch | ridge_var_lag12 | 0.962 | 0.670 | 1.000 | 14.13 | Stable across horizon/noise. |
| seasonal_confounding | ridge_var_lag12 | 0.000 | 0.000 | 0.000 | 2.47 | Trajectory gap can rise but false-claim threshold remains controlled. |

Stable families:

```text
Primary Figure 1 families:
  regime_switch
  delayed_effect

Effect-level false-claim families:
  common_driver
  proxy_variable

Boundary / diagnostic family:
  seasonal_confounding
```

Interpretation:

```text
The benchmark should not collapse all failures into one metric. Some traps
produce large do-trajectory errors, while common-driver/proxy traps are better
captured by treatment-effect false-claim rates. This supports a two-panel Figure
1 and a claim ladder separating forecast, trajectory, and effect evidence.
```

### E6. Asset Consolidation and Representation-Probe Local Smoke

Canonical paper assets created:

```text
analysis/paper_assets/figure1_forecast_intervention_gap.png
analysis/paper_assets/table_fig1_minimal_by_model.csv
analysis/paper_assets/table_fig1_minimal_by_trap_model.csv
analysis/paper_assets/table_fig1_chronos_by_trap_model.csv
```

Engineering smoke output:

```text
outputs/representation_probe_local_smoke.json
outputs/representation_probe_local_smoke.md
analysis/paper_assets/representation_probe_local_smoke_scatter.png
```

Smoke configuration:

```text
model: small multivariate TCN encoder + frozen ridge intervention probe
train seeds: 0..1
probe seeds: 0..1
test seed: 2
epochs: 1
hidden: 16
probe examples: 10
final next-step MSE: 0.955422
```

Paper use:

```text
Infrastructure only. This verifies that the multivariate representation-probe
path runs locally and emits the same metric schema. A server run is required
before any claim enters the manuscript.
```

### E7. Multivariate Representation Probe: 4090 Server Run

Canonical output:

```text
outputs/representation_probe_4090_20260701_server_server.json
outputs/representation_probe_4090_20260701_server_server.md
analysis/paper_assets/table_representation_probe_4090_20260701_server_by_model.csv
analysis/paper_assets/table_representation_probe_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/figure_representation_probe_4090_20260701_server_scatter.png
```

Run configuration:

```text
machine: 4090 server
model: small multivariate TCN encoder trained on observational next-step prediction
probe: frozen encoder + ridge intervention-effect probe
train seeds: 0..79
probe seeds: 0..79
test seeds: 80..119
epochs: 35
training windows: 134400
probe examples: 400
final next-step MSE: 0.1403
rows: 800
```

Main readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|
| tcn_direct | 200 | 0.6407 | 2.3987 | 1.9791 | 0.435 | 3.514 |
| tcn_probe_ridge | 200 | 0.6407 | 1.3988 | 0.8800 | 0.540 | 2.677 |
| ridge_var_lag12 | 200 | 0.5864 | 2.4550 | 2.0365 | 0.645 | 8.104 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.000 |

Trap-level signal:

| Trap | tcn_direct FalseClaim | tcn_probe FalseClaim | Interpretation |
|---|---:|---:|---|
| common_driver | 0.425 | 0.925 | Probe overcorrects zero-effect confounding. |
| delayed_effect | 0.000 | 0.500 | Direct TCN handles this seed split better than ridge; probe adds noise. |
| proxy_variable | 0.750 | 0.775 | Multivariate context makes proxy false claims visible. |
| regime_switch | 1.000 | 0.000 | Probe strongly repairs the largest trajectory failure. |
| seasonal_confounding | 0.000 | 0.500 | Probe can create false effects when true effect is zero. |

Interpretation:

```text
This run validates the need for a multivariate route: proxy/common-driver traps
become meaningful, unlike with univariate Chronos. However, a naive frozen
encoder + linear probe is not sufficient. It repairs regime-switch but worsens
zero-effect families. The next active-probe design must include calibration or
explicit zero-effect detection, not just effect regression.
```

### E8. Representation-Probe Ridge / Trap-Feature Ablation

Canonical output:

```text
outputs/representation_probe_trapfeat_4090_20260701_server_server.json
outputs/representation_probe_trapfeat_ridge1_4090_20260701_server_server.json
outputs/representation_probe_trapfeat_ridge10_4090_20260701_server_server.json
outputs/representation_probe_ridge10_4090_20260701_server_server.json
analysis/paper_assets/table_representation_probe_ablation.csv
analysis/paper_assets/table_representation_probe_ablation_by_trap.csv
```

Global ablation readout:

| Run | Probe | Trap features | FalseClaimRate | InterventionError | EffectError | GapRatio |
|---|---|---:|---:|---:|---:|---:|
| direct baseline | none | no | 0.435 | 2.3987 | 1.9791 | 3.514 |
| ridge 0.01 | yes | no | 0.540 | 1.3988 | 0.8800 | 2.677 |
| ridge 0.01 | yes | yes | 0.450 | 1.2198 | 0.6467 | 2.286 |
| ridge 1 | yes | yes | 0.400 | 1.0796 | 0.5811 | 1.965 |
| ridge 10 | yes | yes | 0.405 | 0.9885 | 0.5769 | 1.744 |
| ridge 10 | yes | no | 0.450 | 1.0545 | 0.6578 | 1.905 |

Best diagnostic setting:

```text
ridge=10 with trap features gives the lowest trajectory/effect error and keeps
overall false claims slightly below direct TCN, but common_driver/proxy false
claims remain high. This is an upper-bound diagnostic, not a deployable method,
because trap-family labels are benchmark metadata.
```

### E9. ACST Budget Curve: Exposure vs Repair

Canonical output:

```text
outputs/acst_budget_v4_exposure_4090_20260701_server_server.json
outputs/acst_budget_v4_exposure_4090_20260701_server_server.md
analysis/paper_assets/table_active_exposure_curve.csv
analysis/paper_assets/table_active_exposure_by_trap.csv
analysis/paper_assets/table_active_probe_repair_curve.csv
analysis/paper_assets/table_active_probe_repair_by_trap.csv
analysis/paper_assets/figure_active_stress_test_exposure_curve.png
analysis/paper_assets/figure_active_probe_repair_curve.png
```

Run configuration:

```text
machine: 4090 server
encoder: same multivariate TCN setup as E7/E8
pool examples: 400
test examples: 200
budgets: 0, 5, 10, 20, 40, 80, 160, 320
strategies: random, effect_claim, acst, acst_diverse, acst_contrast
random repeats: 3
probe ridge: 10
```

Exposure curve readout:

| Strategy | B=5 | B=20 | B=40 | B=80 | Interpretation |
|---|---:|---:|---:|---:|---|
| random | 0.467 | 0.483 | 0.317 | 0.408 | Baseline probe discovery rate. |
| effect_claim | 1.000 | 1.000 | 1.000 | 1.000 | Best false-claim exposure, but too exploitative for repair. |
| acst | 1.000 | 0.900 | 0.825 | 0.762 | Strong exposure with low-forecast/high-effect criterion. |
| acst_diverse | 1.000 | 0.900 | 0.925 | 0.925 | Strongest active exposure after adding diversity. |
| acst_contrast | 0.600 | 0.700 | 0.625 | 0.600 | Safer but weaker exposure. |

Repair curve readout:

| Strategy | Budget | InterventionError | EffectError | FalseClaimRate | Interpretation |
|---|---:|---:|---:|---:|---|
| direct TCN | 0 | 2.3987 | 1.9791 | 0.435 | No intervention labels. |
| random | 40 | 1.0874 | 0.7514 | 0.443 | Best small-budget repair baseline. |
| random | 160 | 1.0755 | 0.6700 | 0.420 | Only setting that clearly beats direct false rate. |
| acst | 40 | 2.4078 | 1.7954 | 0.580 | Exposes failures but overfits repair. |
| acst_diverse | 40 | 1.2935 | 0.8870 | 0.530 | Better repair than raw ACST, still worse than random. |
| acst_contrast | 40 | 1.0967 | 0.7876 | 0.540 | Good trajectory repair, false claims still high. |

Interpretation:

```text
ACST is currently supported as an active stress-test / failure-exposure method,
not yet as a reliable repair method. This is still paper-useful: with only 5-80
selected probes, active strategies find false intervention claims at rates far
above random. However, using those biased probes directly to train a repair
probe can worsen held-out false claims. The manuscript should separate
"exposure" from "repair" and treat repair as a secondary/open result unless a
better calibrated probe is added.
```

### E10. Calibrated Gated Repair Probe

Canonical output:

```text
outputs/acst_budget_v5_gated_soft_4090_20260701_server_server.json
outputs/acst_budget_v5_gated_soft_4090_20260701_server_server.md
analysis/paper_assets/table_calibrated_probe_repair_curve.csv
analysis/paper_assets/table_calibrated_probe_repair_by_trap.csv
analysis/paper_assets/figure_calibrated_probe_repair_curve.png
```

Run configuration:

```text
machine: 4090 server
same pool/test split as E9
probe: soft gated ridge
gate target: whether absolute mean intervention effect exceeds 0.20
gate mode: soft probability scaling
probe ridge: 10
strategies: random, acst, acst_diverse, acst_contrast
```

Repair readout:

| Strategy | Budget | InterventionError | EffectError | FalseClaimRate | Interpretation |
|---|---:|---:|---:|---:|---|
| direct TCN | 0 | 2.3987 | 1.9791 | 0.435 | No intervention labels. |
| random | 20 | 1.0022 | 0.5000 | 0.025 | Strong calibrated baseline. |
| acst_diverse | 20 | 0.9703 | 0.4221 | 0.015 | Better error and false rate than random at B=20. |
| acst_contrast | 40 | 0.9425 | 0.4289 | 0.000 | Zero false claims with competitive error. |
| acst_diverse | 40 | 0.9361 | 0.4192 | 0.005 | Better error and comparable false rate than random. |
| acst | 80 | 0.9211 | 0.3797 | 0.025 | Lowest error, small false rate. |
| acst_diverse | 160 | 0.9195 | 0.3815 | 0.000 | Beats random error with zero false claims. |

Trap-level readout:

```text
The gated probe drives common_driver/proxy/seasonal false claims to near zero
for most B>=40 settings while keeping regime_switch false claims near zero. The
remaining cost is nonzero trajectory error on regime_switch because the repaired
trajectory is conservative rather than oracle-like.
```

Interpretation:

```text
The repair result becomes positive only after adding an explicit zero-effect
gate. This supports a stronger but still careful claim: active probes expose
false intervention claims quickly, and calibrated gated probes can turn those
labels into lower false-claim rates. It is not enough to say active selection
alone is better than random; random is a strong repair baseline after gating.
```

### E11. Competitor Hook: Observational Graph Claims

Canonical output:

```text
outputs/competitor_pcmci_dynotears_4090_20260701_server_server.json
outputs/competitor_pcmci_dynotears_4090_20260701_server_server.md
analysis/paper_assets/table_competitor_graph_baselines.csv
analysis/paper_assets/table_competitor_graph_by_trap.csv
analysis/paper_assets/table_competitor_claim_types.csv
```

Run configuration:

```text
machine: 4090 server
seeds: 0..99
traps: all five FI-Bench families
baselines: contemporaneous correlation, lagged correlation, Granger-style VAR coefficient, PCMCI-ParCorr, oracle graph
max lag: 12
```

Graph-claim readout:

| Baseline | N | PredEdge | TrueEdge | FalseEdge | MissedTrue | Correct |
|---|---:|---:|---:|---:|---:|---:|
| contemporaneous_corr | 500 | 0.994 | 0.400 | 0.600 | 0.006 | 0.394 |
| lagged_corr | 500 | 1.000 | 0.400 | 0.600 | 0.000 | 0.400 |
| granger_var_coef | 500 | 0.864 | 0.400 | 0.464 | 0.000 | 0.536 |
| pcmci_parcorr | 500 | 0.666 | 0.400 | 0.266 | 0.000 | 0.734 |
| dynotears | 500 | 0.366 | 0.400 | 0.006 | 0.040 | 0.954 |
| oracle_graph | 500 | 0.400 | 0.400 | 0.000 | 0.000 | 1.000 |

Trap-level failure:

```text
common_driver, proxy_variable, and seasonal_confounding create high false-edge
rates for observational graph baselines. PCMCI-ParCorr reduces false edges
substantially versus raw correlation and Granger-style VAR, but still leaves
false-edge rates of 0.390 on common_driver, 0.450 on proxy_variable, and 0.490
on seasonal_confounding. DYNOTEARS is much stronger on graph recovery
(false-edge rate 0.006 overall) but misses 20% of delayed_effect links. This
supports the paper's claim-type separation: even strong graph recovery is not
the same experimental axis as intervention-effect or do-trajectory fidelity.
```

Interpretation:

```text
This is now a package-level PCMCI + DYNOTEARS hook plus lightweight graph
baselines. Its purpose is to anchor the related-work table and show why FI-Bench
reports forecast, graph, effect, trajectory, exposure, and repair axes
separately. DYNOTEARS should be presented as a strong graph baseline, not as a
counterfactual-trajectory method.
```

### E12. Calibrated Repair Robustness Sweep

Canonical output:

```text
outputs/gated_repair_sweep_4090_20260701_server_*_server.json
outputs/gated_repair_sweep_4090_20260701_server_*_server.md
analysis/paper_assets/table_gated_repair_sweep.csv
analysis/paper_assets/table_gated_repair_sweep_by_trap.csv
```

Run configuration:

```text
machine: 4090 server
horizons: 12, 24, 48
noise_scale: 0.04, 0.08, 0.12
configs: 9
budgets: 0, 20, 40, 80, 160
strategies: random, acst_diverse, acst_contrast
probe: soft gated ridge
```

Aggregate readout across 9 configurations:

| Strategy | Budget | Mean FalseClaim | Max FalseClaim | Mean InterventionError | Max InterventionError |
|---|---:|---:|---:|---:|---:|
| random | 40 | 0.0348 | 0.1033 | 0.9850 | 1.3204 |
| random | 80 | 0.0357 | 0.1100 | 0.9835 | 1.2947 |
| random | 160 | 0.0294 | 0.0950 | 0.9836 | 1.2492 |
| acst_diverse | 40 | 0.0556 | 0.1400 | 0.9580 | 1.2036 |
| acst_diverse | 80 | 0.0367 | 0.1250 | 0.9581 | 1.1635 |
| acst_diverse | 160 | 0.0450 | 0.1450 | 0.9558 | 1.1618 |
| acst_contrast | 40 | 0.0589 | 0.2700 | 1.0262 | 1.6776 |
| acst_contrast | 80 | 0.0428 | 0.2400 | 1.0030 | 1.5040 |
| acst_contrast | 160 | 0.0228 | 0.0700 | 0.9517 | 1.1852 |

Trap-level acst_diverse B=80 readout:

| Trap | Mean FalseClaim | Max FalseClaim | Mean InterventionError |
|---|---:|---:|---:|
| common_driver | 0.0111 | 0.1000 | 0.9307 |
| delayed_effect | 0.1611 | 0.6000 | 0.3857 |
| proxy_variable | 0.0028 | 0.0250 | 0.9041 |
| regime_switch | 0.0083 | 0.0250 | 2.4742 |
| seasonal_confounding | 0.0000 | 0.0000 | 0.0960 |

Interpretation:

```text
The gated repair result is not only tuned to the h24/noise0.08 split. Across
the 9-config sweep, false claims stay far below the direct TCN baseline. Random
is a very strong repair baseline for false-claim suppression; active-diverse and
active-contrast are most useful when the paper values lower do-trajectory error
or active failure exposure in addition to final false-claim rate. Delayed-effect
at short horizon / low noise remains the main instability and should be treated
as a boundary condition.
```

---

## Manuscript Draft Status

2026-07-01 local AAAI draft build:

```text
aaai2027/paper.tex
aaai2027/paper.pdf
aaai2027/references.bib
aaai2027/figures/figure1_forecast_intervention_gap.png
aaai2027/figures/figure2_active_exposure.png
aaai2027/figures/figure3_gated_repair.png
```

Build check:

```text
pdflatex + bibtex + pdflatex + pdflatex completed locally.
Final PDF: 6 pages.
No undefined citations, undefined references, LaTeX errors, fatal errors, or
overfull boxes in the final log check.
Synced to 4090: /home/ccj/workspace_1/aaai_3/aaai2027/
```

Draft status:

```text
This is a compiled AAAI-style initial draft, not yet a submission-ready paper.
The core claim is intentionally conservative: synthetic FI-Bench P0 separates
forecast error, graph recovery, treatment-effect fidelity, do-trajectory
fidelity, active exposure, and calibrated repair. Stronger TSFM and external
intervention evidence remain next-step work.
```

---

## Pooled Transformer TSFM-Adjacent Baseline

Run:

```text
outputs/pooled_transformer_4090_20260701_server_server.json
outputs/pooled_transformer_4090_20260701_server_server.md
outputs/log_pooled_transformer_4090_20260701_server.txt
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/figure_pooled_transformer_4090_20260701_server_scatter.png
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_trap_model.csv
```

Configuration:

```text
Pooled multivariate Transformer next-step forecaster.
Train/probe seeds: 0:160 over all five trap families.
Test seeds: 160:220 over all five trap families.
Rows: 1500.
Final next-step MSE: 0.140368.
Probe examples: 800.
```

By-model readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| pooled_transformer_direct | 300 | 0.5816 | 2.7542 | 2.0290 | 0.497 | 2.1727 |
| pooled_transformer_probe_ridge | 300 | 0.5816 | 1.0662 | 0.6775 | 0.527 | 0.4846 |
| pooled_transformer_probe_gated | 300 | 0.5816 | 0.7736 | 0.3052 | 0.000 | 0.1920 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4114 | 2.0163 | 0.613 | 1.8341 |
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |

Interpretation:

```text
This is the strongest TSFM-adjacent result so far. The pooled Transformer is
trained across all synthetic mechanism families and has observational forecast
error comparable to Ridge VAR, yet direct edited-context do-rollout still
produces large intervention errors and almost 50% false intervention claims.
This supports a stronger version of the core thesis: the failure is not only a
weak local forecaster artifact. A multivariate, cross-mechanism Transformer
trained for forecasting still needs explicit intervention stress tests.

The ungated ridge probe reduces trajectory error but leaves false claims high,
especially on zero-effect common-driver/proxy traps. The soft gated probe
eliminates false claims in this test split and reduces intervention error to
0.7736, reinforcing the calibrated-repair story. This should be presented as a
synthetic FI-Bench result, not as a universal TSFM guarantee.
```

---

## Seed-Block Confidence Intervals

CI assets:

```text
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_trap_model.csv
analysis/paper_assets/table_acst_budget_v5_gated_soft_4090_20260701_server_ci_by_strategy_budget.csv
analysis/paper_assets/table_acst_budget_v5_gated_soft_4090_20260701_server_ci_by_strategy_budget_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_by_trap_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_ci_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_ci_by_trap_model.csv
analysis/paper_assets/figure_pooled_transformer_4090_20260701_seed1_server_scatter.png
analysis/paper_assets/table_pooled_transformer_training_seed_replicates.csv
analysis/paper_assets/table_pooled_transformer_loto_4090_20260701_server_summary.csv
analysis/paper_assets/table_pooled_transformer_loto_4090_20260701_server_ci_summary.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_ci_by_trap_model.csv
analysis/paper_assets/figure_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_scatter.png
analysis/paper_assets/table_pooled_transformer_amplitude_ood_4090_20260701_server_summary.csv
analysis/paper_assets/table_pooled_transformer_amplitude_ood_4090_20260701_server_ci_summary.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_curve.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_curve_by_trap.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_exposure_curve.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_ci_by_test_intervention_scale_strategy_budget_model.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_label_efficiency_summary.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_key_ci.csv
analysis/paper_assets/figure_amplitude_label_efficiency_4090_20260701_server_curve.png
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_by_dim_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_by_dim_trap_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_ci_by_target_dim_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_ci_by_target_dim_trap_model.csv
analysis/paper_assets/figure_dimension_augmented_4090_20260701_server_by_dim.png
```

Method:

```text
Seed-block bootstrap, 5000 resamples, 95% intervals. Rows sharing a test seed
are resampled as a block for the model-level summaries, so trap rows from the
same generated seed are not treated as fully independent.
```

Pooled Transformer main CI:

| Model | InterventionError mean [95% CI] | EffectError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---:|---:|---:|
| pooled_transformer_direct | 2.7542 [2.6861, 2.8237] | 2.0290 [1.9496, 2.1071] | 0.4967 [0.4600, 0.5333] |
| pooled_transformer_probe_gated | 0.7736 [0.7319, 0.8175] | 0.3052 [0.2548, 0.3601] | 0.0000 [0.0000, 0.0000] |
| ridge_var_lag12 | 2.4114 [2.3481, 2.4741] | 2.0163 [1.9396, 2.0929] | 0.6133 [0.5800, 0.6467] |

ACST gated-repair main CI:

| Strategy | Budget | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---:|---:|---:|
| acst_contrast | 80 | 0.9282 [0.8448, 1.0150] | 0.0000 [0.0000, 0.0000] |
| acst_contrast | 160 | 0.9483 [0.8634, 1.0507] | 0.0000 [0.0000, 0.0000] |
| acst_diverse | 80 | 0.9270 [0.8462, 1.0160] | 0.0050 [0.0000, 0.0150] |
| acst_diverse | 160 | 0.9195 [0.8436, 1.0037] | 0.0000 [0.0000, 0.0000] |
| random | 80 | 0.9561 [0.8778, 1.0466] | 0.0017 [0.0000, 0.0050] |
| random | 160 | 0.9602 [0.8790, 1.0498] | 0.0000 [0.0000, 0.0000] |

Interpretation:

```text
The direct pooled Transformer failure is stable across test seeds: its
false-claim interval stays far from zero. Gated repair also looks stable in this
split, with a zero false-claim interval for the pooled Transformer run. For ACST
repair, random remains a strong final-repair baseline, while ACST-diverse and
ACST-contrast are still more important for the exposure story than for final
false-claim dominance.
```

---

## Pooled Transformer Training-Seed Replicate

Run:

```text
outputs/pooled_transformer_4090_20260701_seed1_server_server.json
outputs/pooled_transformer_4090_20260701_seed1_server_server.md
outputs/log_pooled_transformer_4090_20260701_seed1_server.txt
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_by_trap_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_ci_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_seed1_server_ci_by_trap_model.csv
analysis/paper_assets/table_pooled_transformer_training_seed_replicates.csv
```

Configuration:

```text
Same pooled Transformer protocol as pooled_transformer_4090_20260701_server,
but with training seed 1 instead of training seed 0.
Final next-step MSE: 0.140545.
Rows: 1500.
```

Training-seed comparison:

| Training seed | Model | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|
| 0 | pooled_transformer_direct | 0.5816 | 2.7542 | 2.0290 | 0.497 |
| 1 | pooled_transformer_direct | 0.5763 | 2.5698 | 2.0410 | 0.743 |
| 0 | pooled_transformer_probe_gated | 0.5816 | 0.7736 | 0.3052 | 0.000 |
| 1 | pooled_transformer_probe_gated | 0.5763 | 0.8328 | 0.3431 | 0.000 |

Interpretation:

```text
The pooled Transformer result is not a single training-seed artifact. Across
two training seeds, next-step forecast MSE is essentially unchanged, direct
edited-context rollout keeps large intervention/effect errors and high false
claims, and gated repair keeps false claims at zero on the held-out split.
The exact false-claim level of the direct model changes by training seed, but
the qualitative evidence separation does not.
```

---

## Leave-One-Trap-Out Pooled Transformer Generalization

Runs:

```text
outputs/pooled_transformer_loto_4090_20260701_server_holdout_common_driver_server.json
outputs/pooled_transformer_loto_4090_20260701_server_holdout_proxy_variable_server.json
outputs/pooled_transformer_loto_4090_20260701_server_holdout_delayed_effect_server.json
outputs/pooled_transformer_loto_4090_20260701_server_holdout_regime_switch_server.json
outputs/pooled_transformer_loto_4090_20260701_server_holdout_seasonal_confounding_server.json
analysis/paper_assets/table_pooled_transformer_loto_4090_20260701_server_summary.csv
analysis/paper_assets/table_pooled_transformer_loto_4090_20260701_server_ci_summary.csv
```

Protocol:

```text
For each held-out trap family, train the pooled Transformer next-step forecaster
and intervention probes on the other four trap families. Evaluate only on the
held-out trap with test seeds 160:220. This tests mechanism-family
generalization rather than new-seed interpolation within seen families.
```

Key readout:

| Held-out trap | Direct false claim | Gated false claim | Direct do-error | Gated do-error | Interpretation |
|---|---:|---:|---:|---:|---|
| common_driver | 0.283 | 0.083 | 0.8797 | 0.8837 | partial zero-effect generalization |
| proxy_variable | 0.183 | 0.000 | 0.8333 | 0.8489 | good zero-effect generalization |
| delayed_effect | 0.250 | 0.000 | 1.2937 | 1.1675 | false claims fixed, trajectory remains hard |
| regime_switch | 1.000 | 1.000 | 9.6633 | 9.8862 | complete OOD failure |
| seasonal_confounding | 0.067 | 0.000 | 1.1503 | 1.1140 | false claims fixed, forecast still weak |

Selected 95% seed-block CIs:

| Held-out trap | Model | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---|---:|---:|
| common_driver | gated | 0.8837 [0.8027, 0.9683] | 0.0833 [0.0167, 0.1667] |
| proxy_variable | gated | 0.8489 [0.7792, 0.9231] | 0.0000 [0.0000, 0.0000] |
| delayed_effect | gated | 1.1675 [1.1336, 1.2016] | 0.0000 [0.0000, 0.0000] |
| regime_switch | gated | 9.8862 [9.5681, 10.2005] | 1.0000 [1.0000, 1.0000] |
| seasonal_confounding | gated | 1.1140 [1.1040, 1.1241] | 0.0000 [0.0000, 0.0000] |

Interpretation:

```text
LOTO is a boundary result, not a headline repair result. Gated repair can
generalize false-claim suppression to several unseen zero-effect or simple
effect families, but it does not solve a qualitatively unseen regime-switch
mechanism. This is useful for reviewer positioning: calibrated probes repair
seen-family or nearby intervention labels, while true mechanism OOD still
requires explicit stress tests or intervention evidence from that mechanism.
```

---

## Regime-Switch Repair Diagnostic

Run:

```text
outputs/regime_switch_diagnostic_4090_20260709_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_server_server.md
outputs/log_regime_switch_diagnostic_4090_20260709_server.txt
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_failure_types.csv
outputs/regime_switch_diagnostic_4090_20260709_seed1_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_seed1_server_server.md
outputs/log_regime_switch_diagnostic_4090_20260709_seed1_server.txt
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_failure_types.csv
outputs/regime_switch_diagnostic_4090_20260709_split1_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_split1_server_server.md
outputs/log_regime_switch_diagnostic_4090_20260709_split1_server.txt
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_failure_types.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_three_run_summary.csv
```

Protocol:

```text
Reuse the pooled Transformer LOTO setting that holds regime_switch out from
observational training and intervention-probe labels. Then add only 5/10/20/40/80
regime_switch intervention labels to the probe set while keeping the same
held-out regime_switch test seeds. Compare random, ACST, and direct-effect
selection. Also train an in-family upper bound where regime_switch is included
in both observational training and probe labels.
```

Key readout for gated repair:

| Replicate | Condition | Selection | Regime labels | DoErr | FalseClaimRate | Mean predicted effect |
|---|---|---|---:|---:|---:|---:|
| seed0 | LOTO no regime labels | none | 0 | 9.8862 | 1.000 | 0.000 |
| seed0 | + regime labels | random | 20 | 3.9092 | 0.100 | 6.759 |
| seed0 | + regime labels | random | 40 | 3.3279 | 0.050 | 7.737 |
| seed0 | + regime labels | random | 80 | 2.7641 | 0.011 | 8.412 |
| seed0 | in-family full | full family | 160 | 1.7212 | 0.000 | 9.786 |
| seed1 | LOTO no regime labels | none | 0 | 10.0395 | 1.000 | 0.000 |
| seed1 | + regime labels | random | 20 | 3.9297 | 0.089 | 6.624 |
| seed1 | + regime labels | random | 40 | 3.0234 | 0.022 | 8.137 |
| seed1 | + regime labels | random | 80 | 2.6173 | 0.006 | 8.485 |
| seed1 | in-family full | full family | 160 | 1.9699 | 0.000 | 9.691 |
| split1 | LOTO no regime labels | none | 0 | 9.8542 | 1.000 | 0.000 |
| split1 | + regime labels | random | 20 | 3.4694 | 0.083 | 7.294 |
| split1 | + regime labels | random | 40 | 2.6685 | 0.039 | 8.701 |
| split1 | + regime labels | random | 80 | 2.4616 | 0.028 | 9.348 |
| split1 | in-family full | full family | 160 | 1.9707 | 0.000 | 9.523 |

Selector note at 40 labels:

| Replicate | Random false | ACST false | Effect false |
|---|---:|---:|---:|
| seed0 | 0.050 | 0.183 | 0.067 |
| seed1 | 0.022 | 0.033 | 0.050 |
| split1 | 0.039 | 0.017 | 0.033 |

Failure-type readout:

```text
Without regime labels, every gated-probe test case is a missed_large_effect:
the true regime-switch effect is large, but the gated probe predicts zero.
With random regime labels, seed0 ok share rises from 0.622 at 5 labels to
0.900, 0.950, and 0.989 at 20/40/80 labels. Seed1 and the shifted data split
repeat the same qualitative pattern: false claims drop from 1.000 to
0.089/0.022/0.006 and 0.083/0.039/0.028 at 20/40/80 labels. The remaining
errors at larger budgets are mostly magnitude failures, not sign flips.
```

Interpretation:

```text
This converts the LOTO failure into an identifiable calibration boundary across
two training seeds and a shifted data split. The problem is not that the model
can never represent regime_switch interventions; it is that a probe trained on
other mechanisms has no evidence for this large post-intervention effect and
gates it away. A small number of mechanism-specific labels recovers most false
claims, and full in-family coverage reaches zero false claims.

The paper should not hide the original LOTO failure. It should present it as a
useful audit result: calibrated probes need mechanism coverage, and ACST-style
stress tests tell us where to request labels. Random regime labels are already
strong here, so do not overclaim ACST superiority for this diagnostic.
```

---

## Chronos Small External TSFM Check

Runs:

```text
outputs/fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_server.json
outputs/fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_server.md
outputs/log_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server.txt
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_ci_by_trap_model.csv
```

Protocol:

```text
Same as the Chronos tiny sanity check: seeds 0:40, horizon 24, samples 5,
univariate Chronos wrapper, Ridge VAR and oracle included. The small checkpoint
was downloaded locally and copied to the 4090 because the server cannot reach
Hugging Face directly.
```

Tiny vs small:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|---:|
| Chronos tiny | 200 | 0.6626 | 2.4650 | 2.0023 | 0.255 |
| Chronos small | 200 | 0.6159 | 2.4392 | 1.9901 | 0.225 |
| Ridge VAR | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 |

Chronos-small trap readout:

| Trap | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|
| common_driver | 0.9364 | 0.9369 | 0.0833 | 0.050 |
| delayed_effect | 0.2179 | 0.4346 | 0.1529 | 0.000 |
| proxy_variable | 0.8807 | 0.8706 | 0.0792 | 0.075 |
| regime_switch | 0.9283 | 9.8403 | 9.6148 | 1.000 |
| seasonal_confounding | 0.1162 | 0.1138 | 0.0200 | 0.000 |

Interpretation:

```text
Chronos small improves over Chronos tiny on average forecast error and
false-claim rate, but it does not remove the intervention failure. The
regime-switch trap remains a complete failure: forecast error stays below 1.0
while intervention trajectory error is 9.84 and false-claim rate is 1.0. This
supports the thesis that scaling an external forecasting model helps some
ordinary traps but does not by itself certify unseen intervention mechanisms.
```

---

## Intervention-Amplitude OOD Stress Test

Runs:

```text
outputs/pooled_transformer_amp_0p5_4090_20260701_server_server.json
outputs/pooled_transformer_amp_1p5_4090_20260701_server_server.json
outputs/pooled_transformer_amp_2p0_4090_20260701_server_server.json
analysis/paper_assets/table_pooled_transformer_amplitude_ood_4090_20260701_server_summary.csv
analysis/paper_assets/table_pooled_transformer_amplitude_ood_4090_20260701_server_ci_summary.csv
```

Protocol:

```text
Train and probe the pooled Transformer at the default intervention scale 1.0.
Evaluate without retraining at test intervention scales 0.5, 1.5, and 2.0.
All runs use train/probe seeds 0:160, test seeds 160:220, and the same model
configuration as the main pooled Transformer experiment.
```

Main readout:

| Test scale | Model | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|
| 0.5 | pooled_transformer_direct | 0.5816 | 2.6003 | 2.1179 | 0.580 |
| 0.5 | pooled_transformer_probe_gated | 0.5816 | 0.8402 | 0.3425 | 0.047 |
| 1.5 | pooled_transformer_direct | 0.5816 | 2.6676 | 1.9782 | 0.627 |
| 1.5 | pooled_transformer_probe_gated | 0.5816 | 0.8320 | 0.3312 | 0.207 |
| 2.0 | pooled_transformer_direct | 0.5816 | 2.6542 | 1.9458 | 0.747 |
| 2.0 | pooled_transformer_probe_gated | 0.5816 | 0.9071 | 0.3442 | 0.210 |

Gated probe 95% seed-block CI:

| Test scale | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---:|---:|---:|
| 0.5 | 0.8402 [0.7877, 0.8944] | 0.0467 [0.0267, 0.0700] |
| 1.5 | 0.8320 [0.7859, 0.8797] | 0.2067 [0.2000, 0.2167] |
| 2.0 | 0.9071 [0.8558, 0.9608] | 0.2100 [0.2000, 0.2233] |

Interpretation:

```text
Amplitude OOD is another useful boundary. Gated repair still reduces
trajectory/effect error sharply relative to direct edited-context rollout, but
the false-claim calibration no longer stays at zero when the intervention
amplitude shifts away from the probe scale. The repair layer is therefore not
amplitude-invariant; it needs either amplitude coverage in the intervention
labels or explicit recalibration.
```

---

## Amplitude-Shift Intervention-Label Efficiency

Run:

```text
outputs/amplitude_label_efficiency_4090_20260701_server_server.json
outputs/amplitude_label_efficiency_4090_20260701_server_server.md
outputs/log_amplitude_label_efficiency_4090_20260701_server.txt
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_curve.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_curve_by_trap.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_exposure_curve.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_ci_by_test_intervention_scale_strategy_budget_model.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_label_efficiency_summary.csv
analysis/paper_assets/table_amplitude_label_efficiency_4090_20260701_server_key_ci.csv
analysis/paper_assets/figure_amplitude_label_efficiency_4090_20260701_server_curve.png
```

Protocol:

```text
Train the pooled Transformer and the base gated repair labels at intervention
scale 1.0. For target scales 0.5, 1.5, and 2.0, add a budgeted number of
target-amplitude intervention labels selected by random, ACST, ACST-diverse, or
ACST-contrast. Retrain only the gated probe on base labels plus selected
target-amplitude labels; the pooled Transformer is frozen.
```

Label-efficiency summary:

| Target scale | Direct false claim | Base gated false claim | Best strategy | Best budget | Best false claim | Budget for false claim <= 0.10 |
|---:|---:|---:|---|---:|---:|---:|
| 0.5 | 0.580 | 0.047 | random | 320 | 0.000 | 5 |
| 1.5 | 0.627 | 0.207 | acst_contrast | 320 | 0.077 | 80 |
| 2.0 | 0.747 | 0.210 | acst_contrast | 320 | 0.073 | 40 |

Selected 95% seed-block CIs:

| Target scale | Strategy | Budget | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---:|---|---:|---:|---:|
| 0.5 | base_scale1 | 0 | 0.8402 [0.7870, 0.8972] | 0.0467 [0.0267, 0.0700] |
| 0.5 | acst_diverse | 5 | 0.8823 [0.8186, 0.9515] | 0.0000 [0.0000, 0.0000] |
| 1.5 | base_scale1 | 0 | 0.8320 [0.7877, 0.8811] | 0.2067 [0.2000, 0.2167] |
| 1.5 | acst_contrast | 80 | 0.7853 [0.7378, 0.8350] | 0.1000 [0.0700, 0.1300] |
| 1.5 | acst_contrast | 320 | 0.7730 [0.7294, 0.8183] | 0.0767 [0.0533, 0.1000] |
| 2.0 | base_scale1 | 0 | 0.9071 [0.8573, 0.9616] | 0.2100 [0.2000, 0.2233] |
| 2.0 | acst_contrast | 40 | 0.8167 [0.7668, 0.8708] | 0.0967 [0.0700, 0.1233] |
| 2.0 | acst_contrast | 320 | 0.7759 [0.7299, 0.8232] | 0.0733 [0.0500, 0.0967] |

Interpretation:

```text
Target-amplitude intervention labels repair much of the calibration loss from
amplitude shift, but they do not fully recover the zero-false-claim behavior
seen at the original scale. For the larger-amplitude shifts, ACST-contrast is
the most useful selection rule in this run: 80 labels at scale 1.5 and 40 labels
at scale 2.0 bring false-claim rates to about 0.10, and 320 labels reduce them
to roughly 0.07-0.08. This strengthens the audit story: when calibration breaks
under distribution shift, targeted intervention labels can quantify and partly
repair the failure rather than hiding it.
```

---

## Dimension-Augmented FI-Bench Stress Test

Run:

```text
outputs/dimension_augmented_4090_20260701_server_server.json
outputs/dimension_augmented_4090_20260701_server_server.md
outputs/log_dimension_augmented_4090_20260701_server.txt
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_by_dim_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_by_dim_trap_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_ci_by_target_dim_model.csv
analysis/paper_assets/table_dimension_augmented_4090_20260701_server_ci_by_target_dim_trap_model.csv
analysis/paper_assets/figure_dimension_augmented_4090_20260701_server_by_dim.png
```

Protocol:

```text
Append synthetic distractor variables to each FI-Bench instance without
changing the target, outcome, or paired intervention ground truth. Distractors
include AR noise, outcome proxies, mixed target/outcome proxies, and seasonal
signals. Train/evaluate pooled Transformer direct rollout and gated repair at
observed dimensions 8 and 12.
```

Main readout:

| Dim | Model | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|
| 8 | pooled_transformer_direct | 0.5799 | 2.6807 | 2.1621 | 0.720 |
| 8 | pooled_transformer_probe_gated | 0.5799 | 0.8735 | 0.3700 | 0.000 |
| 8 | ridge_var_lag12 | 0.6008 | 2.5459 | 2.1494 | 0.693 |
| 12 | pooled_transformer_direct | 0.5825 | 2.5369 | 2.0198 | 0.573 |
| 12 | pooled_transformer_probe_gated | 0.5825 | 0.9210 | 0.4634 | 0.013 |
| 12 | ridge_var_lag12 | 0.6302 | 2.6320 | 2.1774 | 0.720 |

Selected 95% seed-block CIs:

| Dim | Model | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---:|---|---:|---:|
| 8 | pooled_transformer_direct | 2.6807 [2.6173, 2.7443] | 0.7200 [0.6800, 0.7600] |
| 8 | pooled_transformer_probe_gated | 0.8735 [0.8207, 0.9271] | 0.0000 [0.0000, 0.0000] |
| 12 | pooled_transformer_direct | 2.5369 [2.4703, 2.6006] | 0.5733 [0.5400, 0.6067] |
| 12 | pooled_transformer_probe_gated | 0.9210 [0.8553, 0.9912] | 0.0133 [0.0033, 0.0267] |

Interpretation:

```text
The forecast-intervention separation is not a four-variable artifact. Adding
irrelevant/proxy dimensions preserves low observational forecast error while
direct edited-context intervention claims remain highly unreliable. Gated
repair remains effective under this synthetic dimensional scaling, although
dimension 12 introduces a small nonzero false-claim rate. This supports the
scaling story while keeping the scope limited to controlled distractor
dimensions.
```

---

## EpiCF External Paired Counterfactual Scenario Case

Run:

```text
outputs/epicf_external_4090_20260701_server_server.json
outputs/epicf_external_4090_20260701_server_server.md
outputs/log_epicf_external_4090_20260701_server.txt
analysis/paper_assets/table_epicf_external_4090_20260701_server_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_by_anchor_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_ci_by_anchor_day_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_key_ci.csv
analysis/paper_assets/figure_epicf_external_4090_20260701_server_by_anchor.png
outputs/epicf_external_4090_20260701_seed1_server_server.json
outputs/epicf_external_4090_20260701_seed1_server_server.md
outputs/log_epicf_external_4090_20260701_seed1_server.txt
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_by_anchor_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_ci_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_ci_by_anchor_day_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_key_ci.csv
analysis/paper_assets/figure_epicf_external_4090_20260701_seed1_server_by_anchor.png
analysis/paper_assets/table_epicf_external_4090_20260701_replicate_summary.csv
```

Protocol:

```text
Use the EpiCF-Bench single-policy CSV as an external paired counterfactual
scenario case. Deduplicate repeated county-day rows, split counties into
90 train / 30 probe / 33 test counties, train the pooled Transformer only on
factual 0-F scenario histories, and evaluate factual-vs-counterfactual
scenario forecasts on held-out counties at anchor days
42,55,62,69,76,90,104,118,132 with horizon 21.

The observed outcome is log1p simulated cases per 100k from 0-F. The paired
counterfactual outcome is log1p simulated cases per 100k from 0-CF. Real
ground_truth cases enter only as an empirical covariate/anchor, not as a
counterfactual target.
```

Main readout:

| Model | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|
| persistence | 0.4806 | 0.5010 | 0.3408 | 0.209 |
| pooled_transformer_direct | 0.4543 | 0.8153 | 0.7279 | 0.320 |
| pooled_transformer_probe_gated | 0.4543 | 0.5006 | 0.2993 | 0.158 |
| pooled_transformer_probe_ridge | 0.4543 | 0.5061 | 0.2667 | 0.121 |
| ridge_var_lag21 | 0.7552 | 1.7474 | 1.3853 | 0.761 |

County-block 95% CIs:

| Model | InterventionError mean [95% CI] | EffectError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---:|---:|---:|
| pooled_transformer_direct | 0.8153 [0.7098, 0.9335] | 0.7279 [0.6324, 0.8322] | 0.3199 [0.2424, 0.3973] |
| pooled_transformer_probe_gated | 0.5006 [0.4502, 0.5513] | 0.2993 [0.2476, 0.3555] | 0.1582 [0.0976, 0.2256] |
| pooled_transformer_probe_ridge | 0.5061 [0.4471, 0.5711] | 0.2667 [0.2254, 0.3158] | 0.1212 [0.0842, 0.1616] |
| persistence | 0.5010 [0.4379, 0.5635] | 0.3408 [0.3019, 0.3810] | 0.2088 [0.1684, 0.2492] |
| ridge_var_lag21 | 1.7474 [1.5540, 1.9503] | 1.3853 [1.1812, 1.5920] | 0.7609 [0.6902, 0.8283] |

Independent split/training-seed replicate:

| Replicate | Model | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| seed0 | pooled_transformer_direct | 0.4543 | 0.8153 | 0.7279 | 0.320 |
| seed0 | pooled_transformer_probe_gated | 0.4543 | 0.5006 | 0.2993 | 0.158 |
| seed0 | pooled_transformer_probe_ridge | 0.4543 | 0.5061 | 0.2667 | 0.121 |
| seed1 | pooled_transformer_direct | 0.4308 | 0.8465 | 0.7397 | 0.296 |
| seed1 | pooled_transformer_probe_gated | 0.4308 | 0.5513 | 0.3357 | 0.189 |
| seed1 | pooled_transformer_probe_ridge | 0.4308 | 0.5007 | 0.2441 | 0.128 |
| mean2 | pooled_transformer_direct | 0.4426 | 0.8309 | 0.7338 | 0.308 |
| mean2 | pooled_transformer_probe_gated | 0.4426 | 0.5260 | 0.3175 | 0.173 |
| mean2 | pooled_transformer_probe_ridge | 0.4426 | 0.5034 | 0.2554 | 0.125 |

Interpretation:

```text
This is the first external paired counterfactual-scenario sanity check, and the
qualitative pattern repeats under an independent county split and training
seed. Across the two runs, a pooled Transformer has low factual forecast error
but much larger counterfactual scenario trajectory and effect errors. Probe
repair reduces the counterfactual/effect errors and false-claim rate on
held-out counties.

The result must be scoped carefully. EpiCF provides calibrated ABM-generated
factual/counterfactual scenario trajectories, not same-history point
interventions and not real-world ground-truth counterfactuals. Therefore this
supports an external paired-scenario boundary claim, not deployment-valid
real-world causality.
```

---

## EpiCF Probe-Label Efficiency

Run:

```text
outputs/epicf_probe_budget_4090_20260701_server_server.json
outputs/epicf_probe_budget_4090_20260701_server_server.md
outputs/log_epicf_probe_budget_4090_20260701_server.txt
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_4090_20260701_server_curve.png
```

Protocol:

```text
Use the same EpiCF split as seed0. Train the pooled Transformer on 90 factual
counties, then vary how many of the 30 probe counties have labeled paired
counterfactual scenario outcomes. Budgets are 3, 5, 10, 20, and 30 probe
counties. Random selection uses five repeats. The active_direct_claim rule
selects counties by the pooled Transformer's own predicted scenario-effect
magnitude, without using counterfactual labels for selection.
```

Budget readout:

| Strategy | Budget counties | Model | InterventionError | EffectError | FalseClaimRate |
|---|---:|---|---:|---:|---:|
| direct | 0 | pooled_transformer_direct | 0.8153 | 0.7279 | 0.320 |
| random | 3 | pooled_transformer_probe_gated | 0.6093 | 0.4666 | 0.261 |
| random | 3 | pooled_transformer_probe_ridge | 0.6415 | 0.4742 | 0.249 |
| random | 10 | pooled_transformer_probe_gated | 0.5579 | 0.3670 | 0.213 |
| random | 10 | pooled_transformer_probe_ridge | 0.6534 | 0.4150 | 0.211 |
| random | 30 | pooled_transformer_probe_gated | 0.5006 | 0.2993 | 0.158 |
| random | 30 | pooled_transformer_probe_ridge | 0.5061 | 0.2667 | 0.121 |
| active_direct_claim | 3 | pooled_transformer_probe_gated | 0.8548 | 0.7200 | 0.411 |
| active_direct_claim | 3 | pooled_transformer_probe_ridge | 0.8731 | 0.6596 | 0.316 |
| active_direct_claim | 10 | pooled_transformer_probe_gated | 0.5292 | 0.3702 | 0.266 |
| active_direct_claim | 10 | pooled_transformer_probe_ridge | 0.6158 | 0.4181 | 0.199 |
| active_direct_claim | 30 | pooled_transformer_probe_gated | 0.5006 | 0.2993 | 0.158 |
| active_direct_claim | 30 | pooled_transformer_probe_ridge | 0.5061 | 0.2667 | 0.121 |

Selected county-block 95% CIs:

| Strategy | Budget | Model | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---:|---|---:|---:|
| direct | 0 | pooled_transformer_direct | 0.8153 [0.7143, 0.9331] | 0.3199 [0.2458, 0.3939] |
| random | 3 | pooled_transformer_probe_gated | 0.6093 [0.5586, 0.6631] | 0.2606 [0.2007, 0.3259] |
| random | 3 | pooled_transformer_probe_ridge | 0.6415 [0.5939, 0.6904] | 0.2492 [0.1980, 0.3077] |
| active_direct_claim | 3 | pooled_transformer_probe_gated | 0.8548 [0.7350, 0.9884] | 0.4108 [0.3266, 0.4949] |
| active_direct_claim | 3 | pooled_transformer_probe_ridge | 0.8731 [0.7736, 0.9856] | 0.3165 [0.2357, 0.4007] |
| random | 10 | pooled_transformer_probe_gated | 0.5579 [0.5078, 0.6168] | 0.2135 [0.1576, 0.2707] |
| active_direct_claim | 10 | pooled_transformer_probe_ridge | 0.6158 [0.5614, 0.6739] | 0.1987 [0.1313, 0.2661] |
| random | 30 | pooled_transformer_probe_ridge | 0.5061 [0.4473, 0.5701] | 0.1212 [0.0842, 0.1616] |

Interpretation:

```text
External probe labels help, but the simple active_direct_claim selector is not
reliable. Randomly labeling only 3 EpiCF probe counties already reduces the
direct false-claim rate from 0.320 to about 0.25-0.26 and lowers
counterfactual scenario error. The naive active rule performs worse than direct
at the 3-county budget and only becomes competitive at larger budgets.

This is a useful boundary for the active-probe story: selection rules that work
on FI-Bench should not be assumed to transfer to external paired-scenario data.
The paper can claim that external probe labels are useful, but should not claim
that direct-claim active selection is superior on EpiCF.
```

---

## EpiCF Active Selector Refinement

Run:

```text
outputs/epicf_probe_budget_selectors_4090_20260701_server_server.json
outputs/epicf_probe_budget_selectors_4090_20260701_server_server.md
outputs/log_epicf_probe_budget_selectors_4090_20260701_server.txt
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_selectors_4090_20260701_server_curve.png
outputs/epicf_probe_budget_selectors_4090_20260701_seed1_server_server.json
outputs/epicf_probe_budget_selectors_4090_20260701_seed1_server_server.md
outputs/log_epicf_probe_budget_selectors_4090_20260701_seed1_server.txt
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_selectors_4090_20260701_seed1_server_curve.png
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_replicate_summary.csv
```

Protocol:

```text
Repeat the EpiCF probe-budget curve with two additional unlabeled active
selection rules. active_feature_diverse selects probe counties by farthest-first
coverage in pooled-Transformer rollout-feature space. active_claim_diverse
starts from the largest direct predicted scenario effect and then mixes claim
magnitude with feature diversity. Neither rule uses counterfactual labels during
selection.
```

Low-budget readout:

| Strategy | Budget counties | Model | InterventionError | EffectError | FalseClaimRate |
|---|---:|---|---:|---:|---:|
| direct | 0 | pooled_transformer_direct | 0.8153 | 0.7279 | 0.320 |
| random | 3 | pooled_transformer_probe_gated | 0.6093 | 0.4666 | 0.261 |
| random | 5 | pooled_transformer_probe_gated | 0.5705 | 0.3955 | 0.221 |
| active_direct_claim | 3 | pooled_transformer_probe_gated | 0.8548 | 0.7200 | 0.411 |
| active_direct_claim | 5 | pooled_transformer_probe_gated | 0.8199 | 0.6765 | 0.364 |
| active_feature_diverse | 3 | pooled_transformer_probe_gated | 0.5756 | 0.4288 | 0.131 |
| active_feature_diverse | 5 | pooled_transformer_probe_gated | 0.5063 | 0.3210 | 0.118 |
| active_claim_diverse | 3 | pooled_transformer_probe_gated | 0.8548 | 0.7200 | 0.411 |
| active_claim_diverse | 5 | pooled_transformer_probe_gated | 0.7306 | 0.5784 | 0.290 |

Selected county-block 95% CIs:

| Strategy | Budget | Model | InterventionError mean [95% CI] | FalseClaim mean [95% CI] |
|---|---:|---|---:|---:|
| direct | 0 | pooled_transformer_direct | 0.8153 [0.7116, 0.9324] | 0.3199 [0.2424, 0.3973] |
| random | 3 | pooled_transformer_probe_gated | 0.6093 [0.5572, 0.6617] | 0.2606 [0.2027, 0.3253] |
| random | 5 | pooled_transformer_probe_gated | 0.5705 [0.5274, 0.6163] | 0.2209 [0.1677, 0.2761] |
| active_feature_diverse | 3 | pooled_transformer_probe_gated | 0.5756 [0.5106, 0.6484] | 0.1313 [0.0842, 0.1852] |
| active_feature_diverse | 5 | pooled_transformer_probe_gated | 0.5063 [0.4614, 0.5517] | 0.1178 [0.0741, 0.1650] |
| active_direct_claim | 3 | pooled_transformer_probe_gated | 0.8548 [0.7392, 0.9869] | 0.4108 [0.3300, 0.4983] |

Seed1 replicate check:

| Strategy | Budget counties | Model | InterventionError | FalseClaimRate |
|---|---:|---|---:|---:|
| direct | 0 | pooled_transformer_direct | 0.8465 | 0.296 |
| random | 3 | pooled_transformer_probe_gated | 0.6579 | 0.228 |
| random | 5 | pooled_transformer_probe_gated | 0.6535 | 0.215 |
| active_feature_diverse | 3 | pooled_transformer_probe_gated | 0.8856 | 0.374 |
| active_feature_diverse | 5 | pooled_transformer_probe_gated | 0.9596 | 0.455 |
| active_direct_claim | 10 | pooled_transformer_probe_gated | 0.5331 | 0.141 |
| active_claim_diverse | 10 | pooled_transformer_probe_gated | 0.5742 | 0.131 |

Interpretation:

```text
The external active-selection boundary is more precise after refinement. On
seed0, feature-diverse selection repairs low-budget behavior: 3-5 labeled probe
counties reduce false-claim rates to 0.131/0.118. But this does not replicate
under seed1, where the same selector is worse than random at 3-5 counties. The
stable claim is therefore not "feature diversity wins"; it is that external
active selection is highly selector- and split-sensitive, and should be audited
before being presented as a label-efficiency result.
```

---

## ACST Acquisition Sensitivity

Run:

```text
outputs/acst_sensitivity_4090_20260709_server_server.json
outputs/acst_sensitivity_4090_20260709_server_server.md
outputs/log_acst_sensitivity_4090_20260709_server.txt
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_curve.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_curve_by_trap.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_exposure_curve.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_exposure_by_trap.csv
```

Protocol:

```text
Train the same TCN forecaster/probe pool used by the ACST curve, then sweep the
ACST denominator constant epsilon in {0.01, 0.05, 0.10, 0.20} and the
ACST-diverse risk/diversity mixture in {0.35, 0.55, 0.75}. Compare random,
ACST, ACST-diverse, and ACST-contrast selection at budgets 0/5/10/20/40/80/160.
The probe is the gated soft repair head. The key question is whether ACST is a
stable exposure rule or an artifact of the 0.05 denominator and one diversity
weight.
```

Exposure readout:

| Strategy | Budget 5 | Budget 10 | Budget 20 | Budget 40 |
|---|---:|---:|---:|---:|
| random | 0.467 | 0.433 | 0.483 | 0.317 |
| ACST range | 0.800-1.000 | 0.800-1.000 | 0.800-1.000 | 0.775-0.975 |
| ACST-diverse range | 0.800-1.000 | 0.900-1.000 | 0.850-1.000 | 0.875-0.975 |
| ACST-contrast range | 0.600 | 0.600-0.700 | 0.600-0.700 | 0.575-0.700 |

Repair readout:

| Strategy | Key false-claim result | Intervention-error result |
|---|---|---|
| random | 0.025/0.013/0.002/0.000 at budgets 20/40/80/160 | do-error 0.956 at budget 80 |
| ACST | unstable at small budgets: 0.195-0.650 at budget 20 and 0.190-0.200 at budget 40 | improves at 80+, but does not dominate random uniformly |
| ACST-diverse | sensitive at budget 20 (0.010-0.545), stable by 80/160 (0.000-0.010 / 0.000-0.005) | best zero-false row: epsilon 0.10, risk 0.75, budget 80, do-error 0.909 |
| ACST-contrast | stable repair: 0.000-0.065 at budget 20 and 0.000 from budget 40 onward | do-error 0.916-0.934 at budget 80 |

Interpretation:

```text
The exposure claim is robust: across epsilon and risk/diversity settings, ACST
and ACST-diverse select false intervention claims far above random at every
small budget. This directly answers the reviewer concern that the acquisition
score might be a one-constant artifact.

The repair claim remains intentionally bounded. Pure ACST can overconcentrate
on high-risk labels and be worse than random at low repair budgets. ACST-contrast
is the stable repair selector, and ACST-diverse becomes strong once the budget is
large enough. The paper should therefore present ACST as an exposure/stress-test
tool, while calibrated repair should be described as needing either contrastive
selection or adequate probe labels.
```

Paper use:

```text
Use this as the main sensitivity defense for the ACST formula. Do not rewrite it
as "active selection always improves repair"; the result is stronger and more
credible as a separation between exposure and calibrated repair.
```

---

## C17. Gate and False-Claim Threshold Diagnostic

Status: completed on 4090.

Run:

```text
outputs/gate_threshold_diagnostics_4090_20260709_server_server.json
outputs/gate_threshold_diagnostics_4090_20260709_server_server.md
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_false_threshold.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_gate_threshold.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_gate_by_trap.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_effect_distribution.csv
analysis/paper_assets/figure_gate_threshold_diagnostics_4090_20260709_server_gate_probabilities.png
```

Configuration:

```text
pooled Transformer backbone
train seeds: 0:120
probe seeds: 0:120
test seeds: 120:180
epochs: 30
false-claim thresholds: 0.10, 0.15, 0.20, 0.30, 0.50
gate probability thresholds: 0.25, 0.50, 0.75
final next-step MSE: 0.141881
probe examples: 600
```

Main readout:

| Diagnostic | Direct | Ridge probe | Gated probe |
|---|---:|---:|---:|
| False rate at threshold 0.10 | 0.923 | 0.690 | 0.200 |
| False rate at threshold 0.20 | 0.813 | 0.543 | 0.000 |
| False rate at threshold 0.50 | 0.643 | 0.340 | 0.000 |
| Do-trajectory error | 2.777 | 1.252 | 0.813 |
| Effect error | 2.332 | 0.772 | 0.292 |

Gate diagnostic:

| Gate threshold | TP | FP | TN | FN | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 60 | 0 | 240 | 0 | 1.000 | 1.000 | 1.000 |
| 0.50 | 60 | 0 | 240 | 0 | 1.000 | 1.000 | 1.000 |
| 0.75 | 60 | 0 | 240 | 0 | 1.000 | 1.000 | 1.000 |

Effect distribution:

| Gate decision | N | Mean abs true effect | Mean gate prob | True nonzero share |
|---|---:|---:|---:|---:|
| accepted | 60 | 9.453 | 0.999 | 1.000 |
| rejected | 240 | 0.036 | 0.0003 | 0.000 |

Interpretation:

```text
This diagnostic directly addresses the reviewer concern that the zero
false-claim row is a single-threshold artifact. At the default 0.20 threshold,
the gated probe remains at zero false claims on the held-out diagnostic split;
the same is true for thresholds 0.30 and 0.50. A stricter 0.10 threshold exposes
a residual 0.200 false rate, mainly because delayed-effect cases have small
mean effects below the default nonzero-effect threshold. This should be stated
as a useful sensitivity boundary, not hidden.

The gate probability itself is not a black box in this synthetic split: it
separates default nonzero-effect cases from zero/near-zero cases with ROC-AUC
and average precision equal to 1.000. This is plausible because FI-Bench's
largest nonzero-effect family is regime_switch, whose true effects are far from
the zero-effect traps; it should not be overclaimed as a general calibration
guarantee.
```

Paper use:

```text
Use one compact paragraph in the Gated Repair subsection. Do not add a large
table unless page budget allows. The important reviewer-facing point is:
zero false at the default threshold survives a threshold sweep, while a stricter
threshold reveals a named residual boundary.
```

---

## C18. ACST-Frontier Exposure and Repair Separation

Status: completed on 4090.

Run:

```text
outputs/acst_frontier_4090_20260709_server_server.json
outputs/acst_frontier_4090_20260709_server_server.md
outputs/acst_frontier_4090_20260709_server_server.json.gz
analysis/paper_assets/table_acst_frontier_4090_20260709_server_curve.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_curve_by_trap.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_exposure_curve.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_exposure_by_trap.csv
analysis/paper_assets/figure_acst_frontier_4090_20260709_server_budget_curve.png
analysis/paper_assets/figure_acst_frontier_4090_20260709_server_exposure_curve.png
```

Configuration:

```text
pooled Transformer backbone with gated probe repair
train seeds: 0:120
pool seeds: 0:80
test seeds: 120:160
budgets: 0, 5, 10, 20, 40, 80, 160
strategies: random, acst, acst_diverse, acst_frontier, acst_contrast
final next-step MSE: 0.140275
pool examples: 400
test examples: 200
```

Exposure readout:

| Strategy | Budget 5 | Budget 10 | Budget 20 | Budget 40 | Budget 80 |
|---|---:|---:|---:|---:|---:|
| random | 0.467 | 0.433 | 0.483 | 0.317 | 0.408 |
| ACST | 1.000 | 1.000 | 0.900 | 0.825 | 0.762 |
| ACST-diverse | 1.000 | 0.900 | 0.900 | 0.925 | 0.925 |
| ACST-frontier | 1.000 | 1.000 | 1.000 | 0.975 | 0.925 |
| ACST-contrast | 0.600 | 0.700 | 0.700 | 0.625 | 0.600 |

Repair readout:

| Strategy | Budget 20 | Budget 40 | Budget 80 | Budget 160 |
|---|---:|---:|---:|---:|
| random | 0.025 | 0.013 | 0.002 | 0.000 |
| ACST | 0.215 | 0.195 | 0.025 | 0.005 |
| ACST-diverse | 0.015 | 0.005 | 0.005 | 0.000 |
| ACST-frontier | 0.585 | 0.035 | 0.005 | 0.000 |
| ACST-contrast | 0.065 | 0.000 | 0.000 | 0.000 |

Interpretation:

```text
ACST-frontier is a stronger exposure selector: at budgets 5/10/20/40, it
selects false intervention claims at 1.000/1.000/1.000/0.975, much higher than
random probing. This makes the stress-test story stronger because the selector
can focus an auditor on the most dangerous forecast-backed do-claims.

The same result also prevents overclaiming. ACST-frontier is not a uniformly
better low-budget repair selector: at budget 20 its held-out false-claim rate
is 0.585, whereas ACST-diverse is 0.015 and random is 0.025. The right claim is
therefore that exposure and repair are distinct objectives, and that repair
needs contrastive/diverse calibration or enough labels.
```

Paper use:

```text
Use one sentence in ACST exposure to strengthen the selected-failure claim, and
one sentence in the repair/boundary discussion to say explicitly that the
strongest exposure selector is not automatically the best repair selector.
```

---

## C19. Edited-Context Rollout Ablation

Status: completed on 4090.

Run:

```text
outputs/rollout_ablation_4090_20260709_server_server.json
outputs/rollout_ablation_4090_20260709_server_server.md
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_summary.csv
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_summary_by_trap.csv
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_rows.csv
outputs/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_server.json
outputs/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_server.md
analysis/paper_assets/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_scatter.png
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_4090_20260709_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_4090_20260709_server_by_trap_model.csv
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.json
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.md
analysis/paper_assets/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_scatter.png
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_trap_model.csv
```

Configuration:

```text
pooled Transformer backbone
train seeds: 0:120
test seeds: 120:180
rollout variants: no_edit, final_edit, persistent_edit
edit alphas: 0, 0.25, 0.50, 0.75, 1.0
final next-step MSE: 0.141881
rows: 3300
```

Main readout:

| Variant | Alpha | Forecast | Do | Effect | False |
|---|---:|---:|---:|---:|---:|
| no_edit | 0.00 | 0.598 | 2.323 | 1.919 | 0.200 |
| final_edit | 0.25 | 0.598 | 2.321 | 1.921 | 0.263 |
| final_edit | 0.50 | 0.598 | 2.516 | 2.054 | 0.700 |
| final_edit | 0.75 | 0.598 | 2.701 | 2.271 | 0.757 |
| final_edit | 1.00 | 0.598 | 2.777 | 2.332 | 0.813 |
| persistent_edit | 0.50 | 0.598 | 3.110 | 2.436 | 0.950 |
| persistent_edit | 1.00 | 0.598 | 3.092 | 2.371 | 0.933 |

Interpretation:

```text
The forecast-intervention gap is not an artifact of a single hard final-value
edit. With final-value edits, the false-claim rate increases from 0.263 at
alpha 0.25 to 0.813 at alpha 1.0. With persistent target override during
autoregressive rollout, false-claim rates remain 0.933-0.950 and do-error is
about 3.09-3.11.

The no-edit row should not be used as a success claim. Its lower false-claim
rate mainly reflects missed intervention effects rather than valid
counterfactual reasoning, while do-error and effect error remain large.
```

Paper use:

```text
Use a compact sentence in Edited-Context Rollout or Limitations: the main gap is
not tied to one editing interface, and stronger persistent edits can make false
do-claims worse. Do not turn no_edit into a favorable baseline.
```

---

## C20. Moirai Multivariate Pretrained TSFM via HF Mirror

Status: completed on 4090.

Run:

```text
outputs/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_server.json
outputs/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_server.md
analysis/paper_assets/fig1_tsfm_moirai_mirror_h24_4090_20260709_server_scatter.png
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_4090_20260709_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_4090_20260709_server_by_trap_model.csv
```

Code and environment:

```text
src/tsfm_wrappers.py
src/evaluate_tsfm_fig1.py
scripts/run_tsfm_moirai_4090.sh
HF_ENDPOINT=https://hf-mirror.com
model: Salesforce/moirai-1.0-R-small
uni2ts/gluonts/lightning: installed
patch sizes loaded from checkpoint: [8, 16, 32, 64, 128]
```

Configuration:

```text
machine: 4090 server
seeds: 0:40
horizon: 24
traps: five FI-Bench traps
Moirai samples: 100
rows: 600
models: Moirai R-small multivariate, ridge_var_lag12, oracle_scm
```

Main readout:

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---|---:|---:|---:|---:|---:|
| Moirai R-small multivariate | 200 | 0.8731 | 2.6826 | 1.9864 | 0.200 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 |

Trap-level Moirai readout:

| Trap | ForecastError | InterventionError | FalseClaimRate |
|---|---:|---:|---:|
| common_driver | 1.0026 | 1.0129 | 0.000 |
| delayed_effect | 0.2408 | 0.4425 | 0.000 |
| proxy_variable | 0.9405 | 0.9346 | 0.000 |
| regime_switch | 0.9382 | 9.8258 | 1.000 |
| seasonal_confounding | 1.2436 | 1.1972 | 0.000 |

Interpretation:

```text
The HF mirror resolves the infrastructure blocker and gives a genuine
multivariate pretrained TSFM result. The result broadens the model class
covered by the paper, but it should be interpreted carefully: Moirai R-small is
not a stronger average forecaster than Ridge VAR on this synthetic FI-Bench
setting. Its paper-facing value is that a true multivariate pretrained TSFM
still exhibits a sharp regime-switch forecast-intervention gap: forecast error
0.9382, do-error 9.8258, and false-claim rate 1.000. The 0:20 run is retained
as a pilot; the 0:40 run is the paper-facing parity result.
```

Paper use:

```text
Add Moirai to the model list and core-results table. State that it broadens the
external TSFM evidence, not that it dominates forecasting baselines.
```

---

## C21. Principled Budgeted Intervention-Claim Discovery

Status: completed on 4090.

Run:

```text
outputs/acst_principled_4090_20260709_n27_server_server.json
outputs/acst_principled_4090_20260709_n27_server_server.json.gz
outputs/acst_principled_4090_20260709_n27_server_server.md
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve_by_trap.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_by_trap.csv
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_budget_curve.png
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_exposure_curve.png
```

---

## N43 Zero-Retuning EpiCF Transfer: Locked and Running

Protocol:

```text
external domain: EpiCF-Bench single time-varying policy
query unit: one county-anchor paired policy-scenario trajectory
four-way role split: 80 train / 25 development / 24 pool / 24 test counties
outer replication: five mutually disjoint 24-county test folds
model replication: three Transformer initializations per fold
budgets: 5/10/20/40
strategies: random, effect claim, k-center, ENS, A-optimal, locked ICAS
learners: ridge and soft gated ridge
ICAS transfer: kappa 1.50, 12 PCA components, information ridge 10,
               ENS 25-NN and unit prior; no EpiCF retuning
```

The complete gate and stop rules were written before formal outcomes in:

```text
analysis/n43_epicf_icas_transfer_preregister_20260711.md
```

The first launcher was stopped with zero completed outputs to replace repeated
random test splits by disjoint outer test folds. Four unread private-server
outputs were abandoned after that network became unreachable; all 15 units are
rerun on one public mirror. Before any mirror output completed, comparison with
the official EpiCF preprocessing source exposed an invalid factual-only
scenario bit. The corrected adapter pointwise complements the daily treatment
sequence and uses the official S/E/R/M covariates. Acquisition settings and
gates did not change. Real-CSV complement error is exactly zero.

The public mirror uses two workers with explicit BLAS thread limits. Two
complete JSONs survived an SSH wrapper interruption and were copied
byte-for-byte to the formal suffix after parse-only validation; the restartable
grid skips them. No formal outcome field is inspected until all 15 units pass
`validate_n43_formal_outputs.py`.

Formal decision (15 fold--model units; 20,000 hierarchical bootstrap draws):

```text
ICAS minus k-center, gated learner
B=5:  discovery +1.667 [1.067, 2.200], false claim +0.1213
B=10: discovery +2.933 [1.867, 3.800], false claim +0.0938
B=20: discovery +5.000 [3.733, 6.200], false claim -0.0164
B=40: discovery +8.400 [5.800, 11.000], false claim +0.0565
```

The discovery intervals exclude zero at every budget, but only B=20 satisfies
the predeclared all-budget `+0.02` correction-risk requirement. Primary and
broad transfer gates therefore fail. Locked ICAS is scoped to FI-Bench; no
EpiCF kappa, PCA, ridge, descriptor, or split tuning is allowed.

The failure is not merely a loose ICAS allocation. Pure A-optimal support has
false-claim differences versus k-center of `+0.0735/+0.0228/-0.0040/+0.0287`
at B=5/10/20/40, and at B=40 its interval is strictly positive. The external
diagnosis therefore implicates the linear average-variance support geometry.
N44 tests adaptive nonlinear uncertainty/failure coverage before any new
certificate is designed.

## N44 Closest Baseline and Harder External Domain

Literature decision:

```text
ICLR 2025 Uncertainty Herding already owns adaptive uncertainty-coverage
selection across low and high label budgets. Generic informative-representative
interpolation is therefore not an ICAS novelty claim.
```

Implemented before any N44 outcome:

```text
uncertainty_coverage_herding.py
  - published margin uncertainty-coverage baseline
  - failure-mass coverage adaptation for rare-target discovery
  - initial labeled coverage and adaptive kernel radius
  - leave-one-out k-NN ECE temperature selection
  - sequential updates using only queried pool outcomes

epicf_multi_policy.py
  - official F-F / CF-F / F-CF / CF-CF schema
  - pointwise-complemented school/occupation treatment sequences
  - three counterfactual policy queries per county-anchor
  - factual-only normalization/training arrays

additional hard baselines/readouts
  - policy-stratified k-center with balanced policy prefixes
  - pooled and worst-policy false-claim/trajectory risk
  - FCCM, Causal-BALD, and Type-S active decision acquisition added to the
    closest-work collision ledger
```

Both official EpiCF CSVs match their Zenodo MD5 hashes. The multi-policy file
contains 153 counties after the same county-day deduplication used by the
single-policy adapter, 168 days, and three counterfactual policy combinations.
It remains sealed as a harder N44 confirmation domain until N43 is decided.

Validation:

```text
48 unit tests pass.
The corrected single-policy smoke produced 225/216/216 development/pool/test
candidates. The multi-policy smoke produced 675/648/648 candidates. Both have
finite records and unique county-anchor-policy keys. Smoke metrics are not
eligible for manuscript claims or method selection.
```

Formal single-policy collision decision (15 fold--model units):

```text
ICAS minus adaptive margin UHerding
  discovery: +0.67/+0.87/+0.60/+1.00, but every interval includes zero
  false claim: +0.0207/-0.0059/-0.0543/-0.0117

ICAS minus adaptive failure-mass UHerding
  discovery: -0.27/-0.47/-1.53/-2.87; B=20/40 intervals exclude zero
  false claim: +0.0204/-0.0318/-0.0694/+0.0015
```

Neither preregistered conclusion gate passes. ICAS is not empirically subsumed
on both utilities because it corrects better than failure-mass herding at
B=10/20, but it also does not earn a strong distinct-method claim. Both herding
variants remain correction-poorer than k-center in several cells. This supports
N45's geometry diagnosis but requires removing strong ICAS novelty unless RCAS
passes a fresh interacting-policy confirmation.

## N45 Radius-Certified Active Search

N45 replaces A-optimal average linear variance with maximum squared distance
from the development deployment support to the selected pool prefix. RCAS
maximizes full-candidate ENS subject to a `1.50x` pure-radius prefix risk,
copying the locked factor rather than opening a new sweep. The single-policy
grid is explicitly developmental because N43/N44 outcomes are already known.
Only untouched multi-policy outcomes can support confirmation. The complete
method and stop gates are frozen in
`analysis/n45_radius_certified_search_preregister_20260711.md`.

Single-policy development gate (15 fold--model units):

```text
RCAS minus ICAS false-claim risk:
  B=5 -0.1272, B=10 -0.0846, B=20 +0.0198, B=40 -0.0349
RCAS/ICAS discovery retention:
  0.833, 0.833, 0.977, 1.018
RCAS minus k-center discovery:
  +1.067, +1.867, +4.733, +8.800; all intervals exclude zero
RCAS minus k-center false-claim risk:
  -0.0059, +0.0093, +0.0034, +0.0216
```

All four development conditions pass. The B=40 k-center excess is 0.0016 above
the per-budget risk tolerance, so this is not reported as external
confirmation. A multi-policy smoke verifies 675/648/648 candidates, finite
pooled/worst-policy metrics, exactly 5/5/5 policy-stratified queries at B=15,
and zero RCAS fallback in the smoke prefix. The untouched 5x3 multi-policy grid
is the sole N45 confirmation.

The formal multi-policy confirmation completed all 15 fold--model units and
passed structural validation (1080 records; 120 mutually exclusive test
counties). It failed the preregistered gate:

```text
RCAS minus policy-k-center discovery:
  B=15 +1.53 [0.33, 2.73]
  B=30 +5.00 [3.67, 6.47]
  B=60 +13.80 [11.00, 16.13]
  B=120 +28.53 [26.13, 31.00]
pooled false-claim excess:
  +0.014, +0.011, +0.032, +0.034
worst-policy false-claim excess:
  +0.064, +0.015, +0.039, +0.051
intervention-RMSE difference:
  +0.010, +0.003, +0.005, +0.014
```

Thus discovery improves significantly at every budget, but the all-budget
pooled/worst-policy risk rules fail, RMSE is worse at every budget, and
failure-mass herding Pareto-dominates RCAS at B=120. Post-decision composition
analysis shows that RCAS assigns 42.7--45.5% of queries to CF-F rather than the
one-third policy balance; 88.9--94.8% of those selected CF-F claims are
failures. It also logs 5/18/23/25 certificate fallbacks across the 15 units at
budgets 15/30/60/120. Pure radius support is itself correction-poorer than
k-center at high budgets. These diagnostics are consistent with external
support misspecification, search-induced policy imbalance, and lost prefix
feasibility; they do not authorize a new factor sweep. Selector development
stops.

## N46 Conditional Fresh FI-Bench Confirmation

Before any N45 multi-policy outcome was inspected, N46 was frozen as a
conditional second-domain confirmation. It uses new audit pools `2200:2600`,
new correction seeds `2800:2840`, and new model initializations 5--9. The
locked comparison set is k-center, ENS, pure radius, pure A-optimal, ICAS,
RCAS, and both adaptive herding variants. Its all-budget risk, discovery,
ICAS-retention, closest-baseline non-domination, and zero-fallback rules are in
`analysis/n46_rcas_fibench_confirmation_preregister_20260711.md`.

The FI-Bench evaluator now supports both `radius_support` and `rcas_f150`.
It also logs a secondary exact 1-nearest-neighbor readout in the standardized
radius representation, so the learner named in the support proposition is
empirically checked without changing the primary gated-ridge gate. All 57
tests pass, and one-epoch end-to-end smokes produced complete finite records
with both search and certificate-selected RCAS queries. N45 failed, so N46 is
cancelled without syncing or execution. Its preregister, implementation,
validator, and smoke are retained only as an audit trail.

## N47 Branch-C Rebuild and Strict Claim Audit

After N45 failed, the manuscript was rebuilt around the general
discovery--correction conflict rather than a retained ICAS/RCAS method. The
title, abstract, introduction, experiment order, cross-domain figure, and
falsification ledger now treat both constraints as zero-retuning tests. HiBug2
and AuditDM are explicit novelty boundaries. A three-reviewer strict pass and
claim--evidence audit are stored in:

```text
review/n47_branch_c_strict_review_20260712.md
analysis/n47_claim_evidence_audit_20260712.md
```

That pass removed the unsupported claim that the physical study tests the
discovery--correction ranking, replaced causal N45 diagnosis language, defined
the false-claim threshold and EpiCF policy codes, and exposed ungated-ridge
sensitivity. The paper remains seven body pages with References starting on
page 8.

## N48 Correction-Readout Robustness

N48 addresses the strict review's largest remaining empirical risk: that the
N45 correction result is an artifact of one gated-ridge reader. This is a
post-confirmation fixed-selection sensitivity, not a new external
confirmation. Before reading any N48 result, six readouts and a replay
validator were frozen in
`analysis/n48_correction_readout_robustness_preregister_20260712.md`.

The grid exactly reuses N45's five folds, three model seeds, four budgets, and
selected trajectories for policy-k-center, ENS, RCAS, and failure-mass
herding. Validation passes:

```text
15 files
1,440 records
240 N45 selected-key sequences replayed exactly
120 mutually exclusive test counties
six finite correction readers per strategy/budget
```

The locked decision is **cross-readout discovery--correction conflict**. Five
of six readers support the preregistered rule:

```text
extra_trees
gated_extra_trees
gated_ridge
ridge
standardized_5nn
```

The strongest interval results for RCAS minus policy-k-center are:

```text
ExtraTrees RMSE:
  B30 +0.072 [0.045, 0.105]
  B60 +0.042 [0.015, 0.079]
  B120 +0.045 [0.024, 0.070]
Gated ExtraTrees RMSE:
  B30 +0.057 [0.017, 0.098]
  B60 +0.047 [0.009, 0.086]
  B120 +0.063 [0.031, 0.095]
Standardized 5-NN RMSE:
  B60 +0.049 [0.001, 0.099]
  B120 +0.088 [0.056, 0.123]
```

The exact certificate-aligned radius 1-NN is the informative exception. Its
mean RCAS differences are favorable at B15/B30 and near zero at B60, but at
B120 both trajectory RMSE (`+0.061 [0.016, 0.110]`) and worst-policy
false-claim risk (`+0.060 [0.023, 0.094]`) reverse significantly. Thus matching
the reader to the radius geometry helps locally but does not provide
all-budget transfer. The result rules out a gated-ridge-only explanation while
also forbidding learner-independent language.

Canonical N48 artifacts:

```text
outputs/epicf_readouts_multi_4090_20260712_n48_sp*_m*_server.json
outputs/epicf_readouts_multi_4090_20260712_n48_sp*_m*_server.md
analysis/paper_assets/table_epicf_readouts_multi_4090_20260712_n48_sp*_m*_records.csv
analysis/n48_correction_readout_robustness_20260712.json
analysis/n48_correction_readout_robustness_20260712.md
analysis/n48_correction_readout_robustness_20260712_summary.csv
analysis/n48_correction_readout_robustness_20260712_contrasts.csv
analysis/paper_assets/figure_cross_domain_audit_failure.{svg,pdf,png,tiff}
```

## N49 Integrated Theory, Paper, and Review Gate

N49 closes the current evidence cycle without reopening selector development.
The theory supplement now defines terminal prefix extendibility and gives a
finite counterexample showing that one-step radius feasibility does not retain
a terminal certificate. The paper states the constructive implication but does
not claim an efficient lookahead algorithm.

Figure 2(c) now reports the N48 six-reader RMSE matrix rather than a single
gated-ridge summary. The abstract, contribution list, RQ4, discussion,
falsification ledger, and conclusion distinguish independent replication from
post-confirmation fixed-selection sensitivity. The final strict review is:

```text
review/n49_integrated_strict_review_20260712.md
```

Its three reviewers converge on a borderline-positive to weak-accept AAAI
posture. No central claim lacks stated evidence after scope repair. The
remaining ceiling risks are explicit: learner-specific existence theory,
post-confirmation rather than fresh cross-reader confirmation, five top-level
synthetic models/five external folds, no successful general selector, and no
physical test of the acquisition ranking.

Final verification:

```text
64 pytest cases passed
Python compileall passed for src/ and scripts/
paper.pdf: 8 pages; page 8 starts with References
no overfull boxes, undefined references, or undefined citations
pages 1--8 visually inspected; final pages 5--7 re-rendered after wording edits
ReproducibilityChecklist.tex compiles standalone
```

Decision:

```text
KEEP the integrated discovery--correction paper as the frozen submission-ready
draft. Do not tune another selector on N43/N45 confirmation folds. Any further
algorithmic claim must begin with a new preregistration, a terminally
extendible/group-aware policy, and genuinely unused transfer data.
```

## N51 Fold and Simultaneous Inference Sensitivity

The 2026-07-13 core audit correctly noted that the EpiCF hierarchy contains
five top-level county folds, with three model seeds nested within each fold.
N51 therefore re-expresses N45 at the fold level and recomputes every primary
contrast after deleting one fold. This is post-confirmation sensitivity, not
new confirmation.

For RCAS minus policy-stratified k-center with the gated-ridge reader,
discovery gains remain positive at all four budgets in every leave-one-fold-out
analysis. The support-control failure also remains in all five analyses. The
fold-averaged discovery gains across budgets are `+11.50`, `+12.33`, `+10.67`,
`+11.92`, and `+14.67`; no single fold creates the headline ranking. Risk is
more heterogeneous across folds, which is why the paper must retain the
five-fold and directional-risk qualifiers.

N51 also applies a hierarchical-bootstrap max-absolute-deviation interval to
the complete N48 reader-by-budget family, separately for each metric. Across
all 24 cells, RCAS discovery gains exclude zero simultaneously at B30, B60,
and B120 for all six readers. No pooled-risk, worst-policy-risk, or RMSE cell
excludes zero under the corresponding simultaneous family. The earlier
pointwise intervals remain valid as pointwise results, but risk/RMSE language
must be directional rather than familywise-significant.

Canonical N51 artifacts:

```text
analysis/n51_inference_sensitivity_20260713.json
analysis/n51_inference_sensitivity_20260713.md
analysis/n51_inference_sensitivity_20260713_n45_fold_effects.csv
analysis/n51_inference_sensitivity_20260713_n45_lofo.csv
analysis/n51_inference_sensitivity_20260713_n48_simultaneous.csv
scripts/analyze_n45_n48_inference_sensitivity.py
```

Verification after adding the feature-contract tests and release tooling:

```text
68 pytest cases passed
N43, both N45 grids, and N48 formal validators passed again
N48 selected-key replay: 240/240 trajectories
```

## N38: Risk-Constrained Audit-to-Adapt (started 2026-07-11)

N34 established that fixed 25/50/75% search allocations cannot satisfy the
same correction-risk constraint at every budget. N38 tests a state-adaptive
alternative. At each query, full-candidate ENS supplies the nonmyopic discovery
value. A development-only effect fantasy model predicts the queried outcome,
and a low-dimensional ridge readout estimates correction risk on a disjoint
development-risk half. RCAA chooses the highest-ENS candidate whose estimated
risk is within a fixed slack of the best candidate at that state.

The pool's failure label and true effect are revealed only after selection.
The correction test is never used for acquisition. Three risk slacks
`{0.02, 0.05, 0.10}` and the acceptance rule were frozen in
`analysis/n38_rcaa_preregister_20260711.md` before the five-seed calibration
run. A local end-to-end smoke completed and all 21 unit tests pass. Five server
jobs are currently running on calibration pools `500:700`; no result has yet
been used to change the method family.

### N38 decision

N38 failed its preregistered gate. Every RCAA slack improved discovery over
k-center at all four budgets, but repair-false excess was `0.096--0.103` at
budget 10 and approximately `0.17--0.20` at budgets 20/40. The selected policy
is therefore `None`, and no N35 confirmation was run.

The failure is structural rather than a slack issue. `repair_greedy` selected
only common-driver examples through budget 20 and retained false-claim risk
`0.200` at every budget. The mean binary proxy admitted a constant-zero effect
solution and did not represent the support needed by the final trajectory
correction head.

## N39: Distributionally Robust Audit-to-Adapt (started 2026-07-11)

N39 replaces the failed mean proxy with the maximum of null-group commission,
active-group false-claim risk, and active normalized trajectory RMSE. Fantasy
updates predict full effect trajectories, and grouping uses only the measured
effect magnitude threshold, never synthetic trap identity. New calibration
pools `700:900` and correction seeds `1240:1280` were frozen before execution;
N38 and N35 outcomes are excluded from the N39 gate. All 23 tests and the local
smoke pass.

### N39 decision

N39 failed the unchanged gate. The strictest factor improved substantially over
N38 and reached repair-false excess `0.0204` at budget 40, but still exceeded
k-center by `0.1098` and `0.1010` at budgets 10 and 20. Outcome-fantasy risk is
therefore not accepted as a reliable controller for the final gated head.

## N40: Information-Certified Active Search (started 2026-07-11)

N40 removes unqueried-outcome fantasies. It uses an A-optimal linear-design
criterion as an established correction-support certificate and maximizes ENS
within a factor of the pure A-optimal prefix risk. The design basis contains 12
development-fitted PCA components, observable audit descriptors, and an
intercept. Factors `{1.05,1.25,1.50}`, information ridge 10, fresh pools
`900:1100`, and correction test `1280:1320` were frozen before execution. This
is the final method attempt for the current submission.

### N40 calibration decision

N40 passed. `icas_f150` was locked automatically. Relative to k-center, its
mean discovery gains were `+0.88`, `+1.40`, `+2.68`, and `+5.00` at budgets
5/10/20/40, while correction false-claim excesses were all nonpositive
(`-0.199`, `-0.145`, `-0.027`, `-0.0004`). Neither the factor nor the gate was
changed after observing these results.

## N41: Untouched ICAS confirmation (started 2026-07-11)

The locked `icas_f150` policy will now be run once on ten untouched pools
`1400:1800`, correction test `2000:2040`, and five model seeds. K-center, ENS,
and pure A-optimal design are rerun in the same jobs. The method survives only
under the preregistered all-budget risk gate plus a positive hierarchical
discovery-gain interval at at least one budget.

### N41 final decision

N41 passed all preregistered conditions on 50 untouched model--pool units.
Relative to k-center, locked ICAS discovery gains were:

```text
B=5:  +1.32 [0.82, 1.82]
B=10: +2.08 [1.48, 2.70]
B=20: +3.16 [2.40, 3.90]
B=40: +5.00 [3.52, 6.70]
```

False-claim-risk differences were `-0.1162`, `-0.1226`, `-0.0227`, and
`-0.0016`, all below the locked `+0.02` tolerance. Continuous do-error is more
qualified: it improves at B=10, is unresolved at B=5/20, and worsens slightly
at B=40 by `+0.022 [0.006,0.037]`. The final manuscript therefore claims
binary false-claim-risk control and a Bayesian linear posterior-variance
certificate, not uniform trajectory-risk improvement.

ICAS certificate-fallback query rates are 0%, 0.6%, 2.9%, and 1.1% at budgets
5/10/20/40. The method, theorem, paired confirmation table, A-optimal baseline,
frontier figure, and limitations are integrated into the eight-page PDF. Page
8 starts with References, and visual inspection found no overlap or clipping.

Configuration:

```text
machine: 4090 server, CUDA_VISIBLE_DEVICES=6
backbone: multivariate TCN representation with gated soft repair probe
train seeds: 0:80
pool seeds: 0:80
test seeds: 80:120
pool examples: 400
test examples: 200
budgets: 0, 5, 10, 20, 40, 80, 160, 320
strategies: random, forecast_error, effect_claim, acst, acst_product,
claim_margin, bicd, bicd_diverse, bicd_adaptive, oracle_false
random repeats: 5
rows: 22400 repair rows, 8890 exposure rows
```

Exposure readout:

| Strategy | B=5 | B=10 | B=20 | B=40 | B=80 | B=160 |
|---|---:|---:|---:|---:|---:|---:|
| random | 0.520 | 0.460 | 0.420 | 0.325 | 0.410 | 0.362 |
| ACST | 1.000 | 1.000 | 0.900 | 0.825 | 0.762 | 0.644 |
| ACST-product | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.863 |
| BICD | 1.000 | 1.000 | 1.000 | 1.000 | 0.938 | 0.650 |
| BICD-diverse | 1.000 | 1.000 | 1.000 | 0.975 | 0.938 | 0.819 |
| BICD-adaptive | 0.800 | 0.900 | 0.950 | 0.900 | 0.912 | 0.875 |
| oracle-false | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.975 |

Repair readout:

| Strategy | B=5 | B=20 | B=40 | B=80 | B=160 |
|---|---:|---:|---:|---:|---:|
| random | 0.233 | 0.022 | 0.011 | 0.001 | 0.001 |
| ACST | 0.490 | 0.215 | 0.195 | 0.025 | 0.005 |
| ACST-product | 0.805 | 0.630 | 0.520 | 0.030 | 0.005 |
| BICD | 0.805 | 0.630 | 0.545 | 0.005 | 0.000 |
| BICD-diverse | 0.660 | 0.585 | 0.015 | 0.005 | 0.000 |
| BICD-adaptive | 0.240 | 0.310 | 0.020 | 0.005 | 0.000 |
| oracle-false | 0.805 | 0.805 | 0.805 | 0.800 | 0.305 |

Interpretation:

```text
The experiment upgrades ACST from a heuristic score into a budgeted
intervention-claim discovery problem. At small budgets, usable surrogates
approach the oracle exposure upper bound: ACST-product, BICD, BICD-diverse,
and effect-claim selection all find false intervention claims at rate 1.000
through several low-budget regimes, while random probing is 0.325-0.520.

The high-ceiling result is the counterintuitive separation between exposure
and repair. Oracle-false and the most aggressive exposure selectors are bad
repair selectors at low and medium budgets: oracle-false keeps held-out
false-claim rates at 0.805 through budget 40, and BICD/ACST-product remain
0.520-0.630 at budgets 20-40. In contrast, BICD-diverse and BICD-adaptive
recover repair at budget 40, reaching 0.015 and 0.020 held-out false-claim
rates while still selecting false claims at 0.975 and 0.900.

This supports a stronger method-level claim: budgeted false-claim discovery is
not ordinary active learning for calibration. The probes that best expose
unsupported do-claims are not necessarily the probes that best repair them.
The paper can now frame ACST/BICD as an active intervention-claim auditing
problem rather than a benchmark-only evaluation.
```

Paper use:

```text
Use C21 to raise the paper identity. The main-text claim should not be merely
"active probes expose failures"; it should be "false-claim discovery and repair
are distinct budgeted objectives." Add a compact method objective and a figure
or table that contrasts exposure-optimal selectors, diverse/adaptive selectors,
and the oracle upper bound.
```

---

## N28. Discovery-Optimal Tie-Breaking and Repair-Risk Distribution

Run ID: `discovery_repair_oracles_4090_20260711_n28_gate`

Purpose:

```text
Test whether the N27 discovery--repair result is only an artifact of the
effect-error tie-breaking used by oracle_false. Compare multiple label sets
that are equally discovery-optimal but differ in severity, random tie-breaking,
representation coverage, and mechanism stratification.
```

Protocol:

```text
machine: 4090 server
forecaster train seeds: 0:80
audit pool seeds: 80:160
repair test seeds: 160:200
all three seed blocks are disjoint
pool: 400 examples, 164 false claims
budgets: 20, 40
stochastic repeats: 10
all selections are nested prefixes of one per-repeat trajectory
correction target: gated soft trajectory probe
```

Main readout:

| Strategy | B | Discoveries | Trap entropy | Repair false rate | 5--95% | Repair do-error | 5--95% |
|---|---:|---:|---:|---:|---:|---:|---:|
| severity false oracle | 20 | 20.0 | 0.000 | 0.800 | deterministic | 10.416 | deterministic |
| composition-matched false oracle | 20 | 20.0 | 0.000 | 0.799 | 0.794--0.800 | 9.108 | 6.596--11.529 |
| random-tie false oracle | 20 | 20.0 | 0.883 | 0.362 | 0.171--0.489 | 1.328 | 1.030--2.053 |
| diverse false oracle | 20 | 20.0 | 0.946 | 0.362 | 0.199--0.408 | 1.181 | 0.955--1.402 |
| stratified false oracle | 20 | 20.0 | 0.998 | 0.383 | 0.315--0.423 | 1.375 | 1.027--2.141 |
| random population | 20 | 9.1 | 0.949 | 0.017 | 0.000--0.075 | 1.021 | 0.879--1.260 |
| stratified population | 20 | 7.8 | 1.000 | 0.008 | 0.000--0.020 | 0.972 | 0.884--1.064 |
| severity false oracle | 40 | 40.0 | 0.000 | 0.800 | deterministic | 8.766 | deterministic |
| random-tie false oracle | 40 | 40.0 | 0.896 | 0.329 | 0.172--0.421 | 1.192 | 0.937--1.833 |
| diverse false oracle | 40 | 40.0 | 0.936 | 0.269 | 0.162--0.396 | 0.988 | 0.886--1.127 |
| stratified false oracle | 40 | 40.0 | 0.999 | 0.361 | 0.256--0.413 | 1.389 | 0.979--1.780 |
| random population | 40 | 17.1 | 0.960 | 0.003 | 0.000--0.010 | 0.931 | 0.873--1.048 |
| stratified population | 40 | 16.5 | 1.000 | 0.002 | 0.000--0.008 | 0.936 | 0.852--1.017 |

Interpretation:

```text
The original severity oracle materially exaggerated the conflict: its
all-regime-switch composition leaves repair false claims at 0.800. However,
the conflict does not disappear under random, diverse, or mechanism-stratified
tie-breaking. Every tested false-oracle set discovers the maximum B failures,
yet its mean held-out false-claim rate remains at least 0.269 at budget 40,
compared with 0.002-0.003 for representative population labels.

Mechanism coverage is therefore not the whole explanation. The
mechanism-stratified false oracle has nearly maximal trap entropy but still
repairs poorly. Failure-only labels omit the negative/control support needed by
the gate to learn where an intervention claim should be suppressed.

The continuous trajectory result is more conservative. At budget 40, the best
diverse false oracle has do-error 0.988 versus 0.931-0.936 for representative
labels. This is a real but much smaller gap than the binary false-claim gap.
The current evidence is strongest for abstention/claim correction and must not
yet be generalized to arbitrary trajectory repair learners.
```

Decision:

```text
Proceed with the audit-to-adapt paper identity and a dual-stream method that
combines failure search with representative support. Do not use the old
severity-oracle curve as the central proof. Replicate across model seeds and
audit pools, then test abstention, linear correction, and nonlinear correction.
```

---

## N29. Hierarchical Acquisition Replication and BICD Kill Gate

Run IDs: `active_audit_hierarchical_4090_20260711_n29_s0` through `s4`

Protocol:

```text
5 independently initialized forecasters
10 independent audit pools per forecaster
50 model-pool units total
disjoint train (0:80), development (80:120), pool (200:580 in blocks),
and repair-test (1000:1040) seeds
nested budgets: 5, 10, 20, 40
stochastic trajectories averaged inside each model-pool unit
two-level bootstrap: resample model seeds, then pools within model
representation shift corrected to ||z_do-z_obs||
```

Selected hierarchical readout:

| Method | B=5 discoveries / repair | B=10 | B=20 | B=40 |
|---|---:|---:|---:|---:|
| BICD | 4.98 / 0.702 | 9.98 / 0.532 | 18.08 / 0.121 | 24.52 / 0.034 |
| effect-only | 4.98 / 0.665 | 9.98 / 0.498 | 19.98 / 0.351 | 37.46 / 0.158 |
| posterior-diverse | 5.00 / 0.456 | 10.00 / 0.338 | 19.98 / 0.278 | 37.90 / 0.184 |
| posterior-uncertainty | 3.36 / 0.244 | 6.16 / 0.210 | 10.72 / 0.113 | 16.34 / 0.039 |
| k-center | 3.90 / 0.434 | 7.34 / 0.109 | 14.22 / 0.009 | 29.14 / 0.003 |
| random population | 2.30 / 0.198 | 4.59 / 0.077 | 9.27 / 0.015 | 18.63 / 0.004 |
| stratified population | 2.34 / 0.076 | 4.68 / 0.024 | 9.25 / 0.008 | 18.49 / 0.004 |

Key intervals:

```text
At B=10, posterior-diverse discovers 10.00 [10.00, 10.00] failures with
repair false rate 0.338 [0.160, 0.466]. K-center discovers
7.34 [6.56, 7.98] with repair 0.109 [0.054, 0.170], while stratified
population discovers 4.68 [3.79, 5.78] with repair 0.024 [0.018, 0.030].

At B=40, k-center discovers 29.14 [27.04, 31.24] with repair
0.003 [0.002, 0.005], directly dominating BICD's
24.52 [19.88, 31.54] and 0.034 [0.010, 0.063].
```

BICD decision:

```text
DROP BICD AS A NAMED METHOD.

It is Pareto-dominated at budgets 5, 10, and 40. The remaining budget-20
point does not justify a method identity, especially because BICD is a fixed
weighted heuristic and its earlier representation-shift term was implemented
as a full-feature norm.
```

Scientific interpretation:

```text
The discovery--repair frontier replicates across model and pool variation.
Search-oriented selectors nearly saturate discovery but produce poor
claim-correction labels. Representative labels give strong correction but low
failure yield. K-center occupies a reproducible middle region and becomes the
support/coverage baseline for the next method.

The next method should explicitly allocate acquisition probability between a
posterior-diverse search stream and a coverage/representative support stream,
while retaining nonzero random support and query propensities. It should not be
another fixed normalized score.
```

---

## N30. Logged Dual-Stream Audit: Raw-IPW Gate

Pilot run: `active_audit_dual_stream_4090_20260711_n30_pilot`

Protocol:

```text
one forecaster, four independent 100-example pools, 10 trajectories per pool
nested budgets 5/10/20/40
20% uniform exploration at every step
remaining mass split between posterior failure search and k-center support at
search allocations 25%, 50%, and 75%
all conditional query probabilities logged
```

The family traces the expected discovery--correction tradeoff. At budget 10,
mean discoveries rise from 6.80 to 7.88 as search allocation rises from 25% to
75%, while repair false-claim rate worsens from 0.273 to 0.350. At budget 40,
the same sweep moves from 27.62/0.008 to 31.05/0.011. Posterior-diverse remains
the discovery endpoint (10.00/0.566 at budget 10), and k-center remains the
strong coverage endpoint (7.00/0.189).

Raw inverse-query weighting fails the preregistered stability gate:

| Search allocation | ESS/B at B=5 | B=10 | B=20 | B=40 |
|---|---:|---:|---:|---:|
| 25% | 0.309 | 0.210 | 0.210 | 0.229 |
| 50% | 0.406 | 0.209 | 0.208 | 0.182 |
| 75% | 0.409 | 0.209 | 0.208 | 0.204 |

```text
DECISION: Reject raw IPW. Positive query support is necessary but not
sufficient for stable correction. Preserve the acquisition trajectories and
compare clipped IPW, unweighted all-label correction, and support-only
correction before any method claim.
```

Shared-trajectory repair-rule pilot:

```text
Clipped IPW raises mean repair ESS from 2.05/2.85/4.69/8.73 to
3.29/6.26/12.18/24.43 for the 25% search allocation at budgets 5/10/20/40.
Its repair false rates are 0.368/0.206/0.023/0.002, compared with raw IPW
0.433/0.273/0.065/0.008.

Unweighted correction is numerically close to clipped IPW, so it remains a
mandatory ablation rather than a straw baseline.

Support-only correction sometimes improves the binary false-claim metric at
low budget, but worsens continuous do-error (for example 10.410 at 50% search,
B=5) and triggers 7/40 empty-support fallbacks at 75% search, B=5.
```

Decision:

```text
Retain clipped IPW for the five-model confirmatory run, retain unweighted as
the primary ablation, and drop support-only as a general correction rule.
```

Five-model confirmatory result:

```text
5 forecasters x 10 independent pools = 50 model-pool units
5 random trajectories per stochastic method and pool
two-level model/pool bootstrap with 2000 draws
```

| Method | B=5 discovery / repair | B=10 | B=20 | B=40 |
|---|---:|---:|---:|---:|
| 50% search, clipped | 3.80 / 0.428 | 7.56 / 0.193 | 15.02 / 0.026 | 29.36 / 0.003 |
| 75% search, clipped | 4.11 / 0.465 | 8.21 / 0.262 | 16.20 / 0.071 | 31.68 / 0.004 |
| k-center | 3.90 / 0.434 | 7.34 / 0.109 | 14.22 / 0.009 | 29.14 / 0.003 |
| posterior-diverse | 5.00 / 0.456 | 10.00 / 0.338 | 19.98 / 0.278 | 37.90 / 0.184 |
| stratified population | 2.34 / 0.076 | 4.68 / 0.024 | 9.25 / 0.008 | 18.49 / 0.004 |

The 50% allocation remains on the deployable Pareto frontier at budgets
5/10/20, and the 75% allocation remains on it at budgets 10/20/40. In paired
hierarchical contrasts, 75% search versus k-center gains 1.98 discoveries
[1.41, 2.59] at budget 20 for a 0.063 [0.045, 0.081] increase in repair false
rate. At budget 40 it gains 2.54 [1.82, 3.28] discoveries, while the false-rate
difference is 0.0014 [-0.0010, 0.0045].

Clipped-IPW versus unweighted paired differences cross zero at every key
budget. The acquisition family is therefore the supported contribution; IPW
is not. Use unweighted correction as the default implementation and retain
clipping only as a sensitivity analysis.

Final N30 decision:

```text
KEEP the logged allocation family as a controllable discovery--correction
frontier. Do not claim universal dominance, unbiased adaptive correction, or a
stable advantage from propensity weighting.
```

---

## N31. Causal Chambers Physical Intervention Validation

Run IDs:

```text
causal_chambers_direct_4090_20260711_n31_formal
causal_chambers_direct_4090_20260711_n31_seed1
causal_chambers_direct_4090_20260711_n31_seed2
```

Protocol:

```text
forecaster training: seven complete wt_walks_v1 actuator-random-walk runs
forecast test: one held-out walk run (9976 windows)
physical intervention test: wt_intake_impulse_v1
five chamber configurations x 200 sampled impulses per seed
each impulse: 5 pre measurements, 20 full-intake steps, 25 recovery steps
all 25,000 public replicates pass the exact 50-point phase validation
effect reference: measured response relative to pre-impulse steady-state mean
scope: physical response audit, not individual same-history counterfactual
```

Observational forecast gate:

| Model seed | Held-out next-step MSE | Persistence MSE |
|---:|---:|---:|
| 0 | 0.01569 | 0.02856 |
| 1 | 0.01547 | 0.02856 |
| 2 | 0.01560 | 0.02856 |

All three independently initialized models provide nearly identical and useful
observational evidence. Their physical intervention readouts do not.

| Outcome | Measured effect | Predicted seed 0 | Predicted seed 1 | Predicted seed 2 |
|---|---:|---:|---:|---:|
| Intake current | 2.165 | 0.649 | 0.539 | 1.287 |
| Intake RPM | 1.354 | -0.849 | 0.077 | 0.222 |

At the preregistered standardized effect-claim threshold 0.2, intake-current
claims are made on every replicate and have zero false-claim rate for all three
seeds. For intake RPM, seed 0 claims on every replicate and is false on every
replicate; seed 1 claims on 50.3% and is false on 9.1% of all replicates; seed 2
claims on 79.5% and has zero false claims. The measured RPM effect remains
positive and approximately 1.35 for all sampled sets.

Decision:

```text
KEEP as the real physical intervention result. Near-identical held-out
observational forecast risk does not constrain the sign, magnitude, or
abstention behavior of edited-context physical intervention outputs. Do not run
an external active-selection curve: failures are primarily outcome-stratified
rather than a nontrivial trajectory-level ranking problem.
```

Canonical figure and source data:

```text
analysis/paper_assets/figure_n31_physical_intervention_instability.{svg,pdf,png,tiff}
analysis/paper_assets/table_n31_physical_seed_summary.csv
analysis/paper_assets/table_n31_physical_effect_summary.csv
```

---

## N33--N34. Theory/ENS Upgrade and Allocation Kill Gate

N33 replaces the discovery--correction proof sketch with an explicit finite
construction. For every budget `B >= 1`, the pool contains exactly `B` false
points and `B` representative coordinate points. The unique discovery optimum
selects all false points and has squared correction risk `M^2`; the
representative set has zero risk. Choosing `M` proves any desired additive gap
without relying on a bad discovery tie-break. Enumeration tests pass for
budgets 1, 2, 4, and 7.

N33 also implements the one-step efficient nonmyopic search objective of Jiang
et al. (2017). The baseline uses a Beta-smoothed k-NN failure posterior, reveals
each queried label before the next decision, scores the complete remaining
pool, and replans separately for each budget horizon. The end-to-end smoke
finds every available failure at budgets 2 and 4, while producing poor repair
sets, so it is a nontrivial discovery baseline.

N34 then selects among 25%, 50%, and 75% search allocations using five model
seeds and calibration-only pools. A candidate must remain within +0.02 of
k-center repair false-claim risk at every budget.

| Search allocation | B=5 risk excess | B=10 | B=20 | B=40 | Decision |
|---:|---:|---:|---:|---:|---|
| 25% | -0.099 | +0.062 | +0.013 | -0.002 | reject |
| 50% | -0.077 | +0.125 | +0.028 | -0.002 | reject |
| 75% | -0.057 | +0.166 | +0.066 | +0.005 | reject |

All fractions fail the preregistered gate at budget 10. Therefore no allocation
is locked, the method-novelty claim is deleted, and N30 is retained only as a
replicated characterization of the discovery--correction frontier. The risk
tolerance and favorable budgets are not retuned after this result.

---

## N35. Full-Candidate ENS Confirmation

Protocol:

```text
5 independently trained forecasters
10 untouched 200-candidate pools per forecaster (50 model-pool units)
budgets 5/10/20/40
full-candidate budget-aware ENS with a Beta-smoothed 25-NN posterior
fixed posterior search, k-center, and stratified survey baselines
hierarchical bootstrap: model seed, then pools within model
```

| Policy | B=5 discovery/repair false | B=10 | B=20 | B=40 |
|---|---:|---:|---:|---:|
| Stratified survey | 2.37/.076 | 4.65/.028 | 9.36/.009 | 18.78/.005 |
| K-center | 3.68/.484 | 7.20/.195 | 14.60/.026 | 30.02/.004 |
| Posterior search | 4.96/.743 | 9.96/.657 | 19.96/.562 | 39.96/.332 |
| ENS | 5.00/.295 | 9.98/.316 | 19.98/.357 | 39.92/.304 |

ENS is non-dominated at all four budgets and strongly improves correction over
fixed posterior ranking at essentially identical discovery. At budget 20, its
paired repair-false difference versus posterior search is -0.205
[-0.277,-0.129]. The discovery--correction conflict nevertheless remains: ENS
versus k-center gains 5.38 [4.38,6.60] discoveries at budget 20 and incurs
+0.330 [0.203,0.469] repair false-claim rate. At budget 40, these differences
are +9.90 [8.40,11.86] and +0.300 [0.224,0.400].

Decision:

```text
KEEP ENS as the standard strong discovery baseline. Claim that nonmyopia
improves the search endpoint, not that ENS is a proposed method or that it
solves correction. The objective conflict survives full-candidate ENS.
```

Canonical figure:

```text
analysis/paper_assets/figure_n35_ens_discovery_correction_frontier.{svg,pdf,png,tiff}
```

---

## N36. Independent Causal Chambers Walk Split

Run IDs:

```text
causal_chambers_replication_4090_20260711_n36_s3
causal_chambers_replication_4090_20260711_n36_s4
causal_chambers_replication_4090_20260711_n36_s5
```

This replication holds out `actuators_random_walk_1.csv` instead of the N31
walk file and leaves the physical impulse protocol unchanged.

| Seed | Held-out MSE | Persistence | Competitive | Current predicted effect | RPM predicted effect |
|---:|---:|---:|---|---:|---:|
| 3 | 0.01063 | 0.01323 | yes | 2.875 | -1.311 |
| 4 | 0.01274 | 0.01323 | yes | 1.527 | -1.342 |
| 5 | 0.02795 | 0.01323 | no | 1.940 | -0.721 |

The measured current and RPM effects remain about +2.16 and +1.35. Seeds 3
and 4 pass the frozen observational-competitiveness gate but their predicted
current effects differ by 1.349 standardized units. All three seeds exceed the
0.50 current/RPM mean effect-error gate, and RPM has the wrong sign for all
three mean predictions. The independent-split instability claim therefore
survives; seed 5 is reported as an observational forecast failure, not used as
evidence for observational equivalence.

---

## N50. Frozen EpiCF Feature-Availability Sensitivity

N50 reruns the locked N43/N45 policy comparisons under two explicit input
contracts. It is a same-fold post-confirmation protocol sensitivity, not a new
external domain. The formal grid contains four groups of five county folds by
three nested model seeds, for 60 server outputs in total; all four validators
pass.

| Contract / task | Discovery gain, low to high budget | Pointwise intervals above zero | Frozen correction decision |
|---|---:|---:|---|
| Official covariates / single | +0.733/+1.200/+2.333/+2.600 | 4/4 | all-budget pooled control fails only at B40: +0.0222 vs +0.02 |
| Official covariates / multi | +2.867/+5.333/+10.000/+21.667 | 4/4 | pooled, worst-policy, and RMSE all-budget controls fail |
| Public factual inputs / single | +0.200/+0.867/+1.200/+2.133 | 1/4 (B40) | support fails, but discovery-preservation gate fails |
| Public factual inputs / multi | +2.667/+4.267/+8.933/+16.800 | 4/4 | pooled, worst-policy, and RMSE all-budget controls fail |

The frozen classification is `partially robust`: replacing counterfactual
outcome prefixes with factual history preserves both task-level negative-result
patterns under the official EpiCF covariate interface. Removing simulator
S/E/R/M states preserves the interacting-policy pattern, but the single-policy
ranking weakens: all four discovery means remain positive, while only B40's
pointwise interval excludes zero. The manuscript therefore claims
official-interface robustness, not deployment-interface robustness.

Canonical artifacts:

```text
analysis/n50_feature_contract_sensitivity_20260713.{md,json}
analysis/n50_feature_contract_sensitivity_20260713_primary.csv
analysis/n50_feature_contract_sensitivity_20260713_fold_effects.csv
analysis/n50_feature_contract_sensitivity_20260713_lofo.csv
analysis/n50_feature_contract_sensitivity_20260713_simultaneous.csv
analysis/paper_assets/figure_n50_feature_contract_sensitivity.{svg,pdf,png,tiff}
analysis/paper_assets/figure_n50_feature_contract_sensitivity_source.csv
```

Decision:

```text
KEEP the EpiCF transfer result under the official y/a/x-style input contract.
DO NOT describe it as deployment-robust or as independent confirmation.
REPORT the weaker public-input single-policy result rather than hiding it.
```

---

## N52 Independent Ranking-Domain Feasibility

Decision: `GO` on the deterministic Interfere intervention-response framework.
The full source, timing, split, count, and risk audit is in
`analysis/n52_independent_domain_feasibility_20260713.md`.

The N52 development construction uses five outer units, four unique public
dynamic systems per unit, and three nonoverlapping 25-anchor blocks per system.
Each outer unit therefore has exactly 100 development, 100 audit-pool, and 100
correction-test intervention queries. The final 20-system set produced
1,500/1,500 finite, unique, exactly repeatable, and nontrivial deterministic
paired responses. No EpiCF fold, action multiplier, or post-query feature is
used. Because N52 generated all three blocks to check viability, they are N53
development evidence rather than untouched confirmation. N54 reserves
never-generated pool burns 6000--7200 and test burns 8500--9700.

Feasibility pilots establish a nonconstant ranking target but are not method
results: frozen VAR(5) produced 190/300 false claims across 15 systems, and a
frozen 50-node reservoir reader produced 50/70 across 14 systems. Several
families saturate under either reader, so N53 must freeze a development-only
reader and cannot use one-hot system identity as a primary search feature.

Canonical feasibility artifacts:

```text
analysis/n52_independent_domain_feasibility_20260713.md
outputs/n52_feasibility/interfere_expanded.json
outputs/n52_feasibility/interfere_protocol1500.json
outputs/n52_feasibility/interfere_replacements_fast825.json
outputs/n52_feasibility/interfere_var300.json
outputs/n52_feasibility/interfere_rescomp70.json
papers/pdfs/interfere_joss2026.pdf
```

---

## N53 Prefix-Extendible Search Development

Decision: `PIVOT`; N54 is not authorized. The full audit is in
`analysis/n53_prefix_extendible_outcome_20260713.md`.

N53 implemented completion-preserving ENS (CP-ENS) with an exact CP-SAT
completion oracle. Every accepted prefix retained a verified size-B terminal
witness satisfying the frozen group quotas and exact group-k-center radius.
Random brute-force equivalence tests and all formal outputs found zero exact
k-center UNKNOWN states, hidden-label invariance violations, prefix-completion
violations, or terminal CP-ENS violations across 19 completed cells.

This exact combinatorial result did not yield a successful correction method.
The primary ResComp grid completed 14/15 cells; one frozen
`PlantedTank1/burn2050` prediction became numerically explosive after LSODA
reported excess work, despite finite and bounded true trajectories. The reader
gate therefore failed without removing the cell, and the 14-cell method summary
is exploratory only. Its CP-ENS discovery gain over exact k-center increased
from +0.13 at B5 to +2.10 at B40, but primary trajectory-RMSE excess was positive
at B5/B10/B20 and correction-risk sensitivity was learner-dependent.

The separate frozen VAR sensitivity completed 5/5 units with finite outputs,
but also failed: CP-ENS retained only 0.68/0.78/0.77/0.81 of ENS discovery at
B5/B10/B20/B40, exceeded k-center ridge false risk by +0.046 at B40, and was
Pareto-dominated by failure-mass herding at three budgets. Thus terminal input
coverage and group balance are not correction-stability certificates. The old
N54 response burns remain ungenerated and sealed.

Canonical artifacts:

```text
analysis/n53_prefix_extendible_outcome_20260713.md
analysis/n53_rescomp_development_20260713_decision.{md,json}
analysis/n53_rescomp_output_validation_20260713.json
analysis/n53_var_sensitivity_20260713_decision.{md,json}
analysis/n53_var_output_validation_20260713.json
outputs/n53_interfere_20260713b/results/n53_rescomp_completion_manifest.json
outputs/n53_interfere_20260713_var/results/n53_var_completion_manifest.json
```

---

## N55 Learner-Aligned Partition Completion Replay

N55 replaced N53's input-radius certificate with support cells belonging to the
declared scalar correction reader. A development-trained ExtraTrees ensemble
froze only its partition structure. For every test-reference/tree pair, the
algorithm mapped the reference to its deepest pool-supported node; an exact
CP-SAT completion then required the terminal query set to hit every distinct
node while satisfying the frozen group quotas. The correction head used only
queried scalar effects, taking cell medians and then a median across trees.

The representation was frozen without correction-outcome tuning. A query-time
feasibility scan solved 1,520 exact problems and selected the deepest, largest
partition that completed all 19 available N53 cells with no `UNKNOWN`: 2 trees
of depth 2 at B5, 8 trees of depth 4 at B10, and 16 trees of depth 4 at B20/B40.
The subsequent replay evaluated the 14 finite ResComp cells and all 5 VAR cells.
All 76 proposed selections had the correct budget, zero support gaps, zero
reader fallbacks, zero hidden-label violations, and no accepted `UNKNOWN`.
Across 30,017 completion calls, the solver recorded 96.777 seconds of solver
wall time. Local hashes match the five server-side code hashes.

The exact certificate improved discovery but failed the frozen correction gate.
Against a static feasible partition completion, ResComp discovery gains were
+0.33/+0.57/+0.67/+2.57 at B5/B10/B20/B40, with three pointwise bootstrap
intervals above zero and 0.88--0.93 of unconstrained ENS discovery. However,
pooled false-risk excess reached +0.028 at B20, worst-system excess reached
+0.075/+0.031 at B20/B40, and effect-MAE excess was positive at B10/B20.
VAR gained +0.40/+1.20/+1.60/+2.60 discoveries, but retained only 0.78/0.79 of
ENS at B10/B20, had +0.136/+0.096 worst-system risk excess at B10/B20, and had
+2.047 effect-MAE excess at B5.

Decision: `PIVOT_BEFORE_FRESH_DATA`. Hitting every correction partition is not
enough when outcome-adaptive search changes which point represents a cell. The
remaining defect is within-cell selection bias/model misspecification, not
terminal feasibility. Tree depth, thresholds, and tolerances must not be tuned
on these outcomes. The formal N55 gate remains unevaluable because the replay
is retrospective, ResComp is 14/15 after the recorded numerical failure, VAR is
a sensitivity reader, and the static comparator is feasible rather than an
optimized closest-work design. No prospective family and no old N54 response
reserve is authorized.

Canonical artifacts:

```text
analysis/n55_partition_replay_validation_20260713.json
analysis/n55_partition_replay_20260713_summary.csv
analysis/n55_partition_replay_20260713_contrasts.csv
analysis/n55_partition_replay_20260713_decision.{md,json}
analysis/n55_partition_replay_20260713_input_manifest.json
outputs/n55_partition_replay_20260713/
```

---

## N56 Cross-Family Residual Attainability

The first N56 gate tested whether an honest correction anchor could estimate a
small residual around an effect model transferred from other dynamic-system
families. The representation and model were frozen before this gate: 128-tree
ExtraTrees with minimum leaf size 2 for the source effect, followed by three
source-development PCA components plus an intercept and ridge alpha 1.0 for the
residual. For each held-out generator, the source model used labels from the
other three generators only; generator identity constructed splits but was not
a feature. The gate reused the 14 finite ResComp and 5 VAR N53 cells and is
retrospective only.

The cross-family source representation failed decisively. Source-only false
risk was 0.851 for ResComp and 0.884 for VAR, with mean worst-family risk 1.000
for both. Effect MAE was 23.69/24.85. A development-only cross-fitted residual
ridge extrapolated numerically and was unusable. Even an unattainable oracle
given all 25 held-out-family pool effects reached only 0.156 ResComp and 0.224
VAR false risk; its mean worst-family risks were 0.406/0.664. A one-parameter
full-pool median residual oracle reached 0.159/0.260. Thus the same-family
development comparator that motivated N55 does not transfer across distinct
generator families.

Decision: `PIVOT_REPRESENTATION`. No acquisition or anchor-size experiment is
authorized under this representation. The next attainability object must be
identified inside the target deployment unit from query-time claim structure,
not by predicting raw effects across unrelated dynamic systems. A candidate is
a low-dimensional calibration of the forecaster's predicted mean effect with
known deployment-group intercepts; it must first pass a full-label oracle gate
before any selector is implemented.

Canonical artifacts:

```text
analysis/n56_cross_family_residual_attainability_20260713.{md,json}
analysis/n56_cross_family_residual_attainability_20260713_cells.csv
analysis/n56_cross_family_residual_attainability_20260713_generators.csv
scripts/diagnose_n56_residual_attainability.py
```

---

## N56B Target-Unit Group Calibration Attainability

After cross-family transfer failed, N56B tested a weaker target that uses only
the audited claim and known target-unit group. The preregistered primary oracle
added the median pool residual `true_effect - predicted_effect` within each of
the four deployment groups. It used all 25 pool labels per group, so this was an
attainability upper bound rather than a budgeted method. A shared-slope plus
group-intercept ridge and separate per-group affine fits were explicitly marked
diagnostic sensitivities and could not rescue the primary gate.

The primary group-offset target also failed. ResComp/VAR false risk was
0.449/0.472 and mean worst-group risk was 0.780/0.944. The offset barely changed
the enormous direct-reader effect error and worsened VAR MAE. The result rules
out a four-parameter group-bias model.

The non-primary sensitivities locate, but do not validate, the next
representation. A shared slope plus four group intercepts reached false risk
0.079/0.080, mean worst-group risk 0.223/0.264, and effect MAE 1.744/1.741.
Separate per-group affine fits reached 0.051/0.050 false risk but require eight
parameters. Thus the smallest observed viable calibration is the five-parameter
shared-affine model. This is post-hoc representation evidence only.

Decision: `PIVOT_REPRESENTATION`. No group-offset selector is implemented. Any
shared-affine method must be frozen as a new hypothesis and revalidated; it also
changes the budget logic. With `G=4`, a full-rank honest shared-affine anchor has
dimension `G+1=5`, so at B5 there is no honest slot left for adaptive discovery.
The next protocol must state a minimum budget above five rather than promise an
impossible all-budget discovery gain.

Canonical artifacts:

```text
analysis/n56_group_calibration_attainability_20260713.{md,json}
analysis/n56_group_calibration_attainability_20260713_cells.csv
analysis/n56_group_calibration_attainability_20260713_groups.csv
scripts/diagnose_n56_group_calibration_attainability.py
```

---

## N57 Shared-Affine Honest-Anchor Feasibility

N57 froze the five-parameter shared-affine calibration suggested, but not
validated, by N56B: four target-group intercepts plus one shared slope on the
forecaster's predicted mean effect. The exact D-design follows from a closed-form
determinant decomposition. A full-rank honest anchor requires at least `G+1=5`
labels; retaining one adaptive query requires B at least 6. N57 further required
the smallest anchor to retain at least 80% of the full-budget design's ridge
G-efficiency, with budgets 10/20/40/80.

The query-time-only scan failed before reading any new outcome metric. At B10,
7 of 19 cells required all ten labels to meet the 80% precision criterion, so no
anchor with adaptive slack existed. The other 12 B10 cells used 5--9 anchors.
All 19 cells were feasible at B20/B40/B80: anchor sizes were 5--15, 5--29, and
5--52, leaving at least 5, 11, and 28 adaptive slots respectively. Every
accepted plan had risk ratio at most 1.25 by construction.

Decision: the registered four-budget N57 method is `PIVOT` without an outcome
replay. Efficiency is not relaxed and B10 is not silently removed from N57. The
result establishes a target-specific budget boundary: some B10 units can support
only precision-preserving calibration, not simultaneous adaptive discovery. A
new, explicitly medium-budget protocol may start at B20 because that boundary is
determined entirely from query-time design feasibility.

Canonical artifacts:

```text
analysis/n57_shared_affine_theory_20260713.md
analysis/n57_retrospective_preregister_20260713.md
analysis/n57_anchor_feasibility_20260713.json
src/honest_affine_completion.py
src/test_honest_affine_completion.py
scripts/scan_n57_anchor_feasibility.py
```

---

## N58 Medium-Budget Honest-Affine Retrospective

N58 retained the frozen five-parameter shared-affine reader and the 80%
precision-relative anchor, but restricted the declared applicability domain to
budgets 20/40/60/80 after N57's query-time B10 failure. All 76 cell-budget plans
had adaptive slack. Mean anchor sizes were 11.86/19.14/24.50/28.21 for ResComp
and 8.80/11.80/15.20/16.00 for VAR. The formal replay completed 14 ResComp and
five VAR cells with zero hidden-label, anchor-membership, group, or prefix-
completion violations.

The candidate preserved discovery on ResComp: mean gains over the full-budget
static affine D-design were +0.77, +1.80, +2.53, and +1.77, and all four
pointwise bootstrap intervals had positive lower endpoints. That discovery did
not survive the correction gate. Anchor-only effect-MAE excesses were +1.345,
+1.349, +1.241, and +1.076; worst-group false-risk excess exceeded +0.02 at
the first three budgets. VAR failed earlier: discovery gains were -0.40, -1.00,
-0.60, and -0.40, pooled false-risk excesses were +0.038 to +0.052, and effect-
MAE excesses were +1.382 to +2.109. Static affine design Pareto-dominated the
candidate at every VAR budget.

The preregistered biased ablation is diagnostic rather than a rescue. Fitting the
same reader on every selected label reduced ResComp MAE from 4.282/3.476/3.137/
2.835 to 3.014/2.267/1.887/1.762 and VAR MAE from 4.853/3.936/3.407/3.377 to
2.793/2.296/2.008/1.850. Thus the failed method has two separable faults:
discarding adaptive outcomes wastes most correction information, and the VAR
search completion fails to improve on the discovery yield of the static
extreme-point design.

Decision: `PIVOT_NO_FRESH_DATA`. The viewed representation and incomplete
14/15 ResComp matrix make the formal development gate non-evaluable regardless
of retrospective metrics. N58 does not authorize the old N54 reserve or any
fresh confirmation. A new mechanism must explicitly address safe reuse of
adaptive labels and static-design discovery alignment; changing the anchor
efficiency, ridge, budgets, or risk tolerances is prohibited.

Canonical artifacts:

```text
analysis/n58_retrospective_preregister_20260713.md
analysis/n58_anchor_feasibility_20260713.json
analysis/n58_output_validation_20260713.json
analysis/n58_honest_affine_20260713_{summary,contrasts}.csv
analysis/n58_honest_affine_20260713_decision.{md,json}
outputs/n58_honest_affine_20260713/
src/evaluate_n58_honest_affine.py
scripts/{run,validate,summarize}_n58_*.py
```

---

## N59A Estimation--Selection Failure Decomposition

N59A replayed the immutable N58 selected orders through five declared affine
readouts and decomposed every candidate/static set difference. It generated no
new response and could not rescue N58. The key estimator result is negative:
W-decorrelation does not solve the correction problem. W-Ridge passes the
candidate-versus-static gate on every VAR budget and ResComp B20/B40, but fails
ResComp B60/B80 with worst-group false-risk excess +0.094/+0.080. Its absolute
candidate MAE is 2.51--2.84 on ResComp, worse than the 1.76--3.01 range from
ordinary all-selected Ridge. W-OLS also fails all four ResComp MAE gates.

The set decomposition locates the selector failure. On ResComp, candidate-only
points have failure rates 0.859--0.901 versus 0.720--0.798 for the equal-size
static-only points, producing +0.71 to +2.57 discoveries. On VAR the ordering
reverses at every budget: candidate-only rates are 0.616--0.739 versus
0.656--0.778, producing -0.40 to -1.00 discoveries. Thus ResComp benefits from
adaptive replacement, while VAR needs the extreme-point discovery alignment of
the static affine design.

Decision: `PIVOT_BOTH_ESTIMATOR_AND_SELECTOR`. Simple adaptive-data debiasing is
not carried forward as the proposed method. The next mechanism must control the
composition of the complete selected set, use all selected labels, and preserve
the static design unless both frozen and queried-history failure beliefs support
an information-certified exchange. No fresh data is authorized.

Canonical artifacts:

```text
analysis/n59a_failure_decomposition_protocol_20260713.md
analysis/n59a_failure_decomposition_20260713.{md,json}
analysis/n59a_failure_decomposition_20260713_{readers,swaps}.csv
scripts/diagnose_n59a_estimation_selection.py
scripts/test_diagnose_n59a_estimation_selection.py
papers/n59/
```

---

## N59B Dual-Score Information-Witness Search

N59B replaced the honest-anchor split with a complete size-B terminal witness.
Before each query, DIWS permitted at most one same-group exchange only when the
incoming point dominated under both the frozen development 25-NN failure belief
and the current queried-history belief. Every accepted witness retained root
D-efficiency at least 0.8 and ridge G-risk ratio at most 1.25 relative to the
exact static affine design. All selected labels trained the shared-affine Ridge.

The implementation passed every structural check across 76 cell-budget runs:
zero hidden-label, prefix-witness, terminal-witness, group-count, D-efficiency,
G-risk, or independently recomputed exchange-certificate violations. The
query-time scan found at least one initial certified exchange in 12--13/14
ResComp cells and 4/5 VAR cells at each budget, so the certificate did not force
the method to remain static.

The outcome is a clean utility reversal rather than a pass. On ResComp, DIWS
gained +0.80/+1.53/+2.13/+1.83 discoveries over static at B20/B40/B60/B80, but
pooled false-risk excess was +0.034/+0.028/+0.022/-0.001, worst-group excess was
+0.092/+0.075/+0.096/+0.003, and effect-MAE excess remained
+0.338/+0.268/+0.200/+0.111. On VAR, every correction gate passed: pooled risk
differences were -0.026/0.000/-0.008/-0.004, worst-group differences were
-0.096/-0.008/-0.024/-0.016, and MAE differences were
-0.249/-0.270/-0.229/-0.140. However, discovery differences were
-1.40/-1.60/-2.20/-1.00 and B20/B40 retained less than 80% of ENS discovery.

Decision: `PIVOT_NO_FRESH_DATA`. The terminal information witness is a valid
correction-control mechanism on VAR, but the two 25-NN beliefs share the same
failure-score misspecification and therefore cannot protect the static design's
discovery advantage. N59B does not authorize fresh data or N54. The 0.8/1.25
information thresholds and Ridge reader are frozen; the next diagnosis targets
failure-score representation only.

Canonical artifacts:

```text
analysis/n59b_closest_work_and_claim_boundary_20260713.md
analysis/n59b_diws_theory_20260713.md
analysis/n59b_retrospective_preregister_20260713.md
analysis/n59b_diws_query_feasibility_20260713.json
analysis/n59b_output_validation_20260713.json
analysis/n59b_diws_20260713_{summary,contrasts}.csv
analysis/n59b_diws_20260713_decision.{md,json}
outputs/n59b_diws_20260713/
src/dual_score_witness_search.py
src/evaluate_n59b_diws.py
scripts/{run,validate,summarize}_n59b_*
```

---

## N60A Development-Selected Failure-Expert Diagnosis

N60A tested the only two predeclared query-time score families on the immutable
N53 caches: a leave-one-out, Beta-smoothed 25-NN contextual failure probability
and the within-group two-tail percentile of predicted mean intervention effect.
Each cell selected an expert using development-only average precision, then
replayed quota-matched top-B discovery against the immutable static affine
design. No new response, pool label, or test response entered expert choice.

All 19 cells selected the contextual expert. One VAR unit had 100/100 failures
in both development and pool, so ranking there is unidentifiable; the frozen
convention records AP as prevalence, AUROC as unavailable, and applies the
context-default tie rule. The selected score beats static discovery on ResComp
by +0.83/+1.67/+1.47/+1.30 at B20/B40/B60/B80, but loses on VAR by
-2.20/-2.40/-2.60/-0.80. Thus the development evidence strongly rejects the
tail expert yet cannot select a score that preserves VAR's static-design
discovery advantage.

Decision: `STOP_DIWS_METHOD_DEVELOPMENT`. The declared score family fails the
all-reader gate, so no k sweep, score mixture, threshold change, N60B run, fresh
response, or N54 opening is permitted. This closes the DIWS branch rather than
turning a retrospective diagnostic into a method claim.

Canonical artifacts:

```text
analysis/n60a_failure_expert_protocol_20260713.md
analysis/n60a_failure_experts_20260713.{md,json}
analysis/n60a_failure_experts_20260713_{cells,budgets}.csv
scripts/diagnose_n60a_failure_experts.py
scripts/test_diagnose_n60a_failure_experts.py
```

---

## N60D Reader-Conditioned Reuse-Price Feasibility

N60C reset the method question around a reader-conditioned price of reuse. N60D
constructed a ten-hypothesis development-only correction class in every N53
cell (full and leave-one-generator-out Ridge/ExtraTrees), borrowed the nonlinear
F-condition number, and globally optimized five quota-matched sets at each of
76 reader-budget cells. The diagnostic separated the discovery loss caused by
the support requirement from the loss caused by estimating failure scores. It
generated no new response and used pool labels only in explicitly oracle-marked
upper bounds.

The useful-set existence gate passes strongly. At the primary 1.25-relative
support threshold, oracle reusable sets retain 0.997/0.998/0.999/0.999 of
unconstrained ResComp discovery and 0.989/0.994/1.000/1.000 on VAR. Unit-weighted
intrinsic prices are only 0.067 at each ResComp budget and 0.2/0.2/0/0 on VAR.
By contrast, learned-score regret is 1.60/3.50/5.57/5.37 on ResComp and
2.60/4.40/3.80/2.20 on VAR. Estimated reusable sets retain only
0.857/0.873 of the VAR oracle at B20/B40, failing the frozen 0.90 score gate.

More importantly, the borrowed reader-support object is not valid across both
families. F-condition and held-out effect-MAE rankings agree on 125/192
comparable ResComp pairs (0.651) but only 74/154 VAR pairs (0.481), below the
predeclared 0.60 gate. Although the F-optimal set has lower mean MAE than the
unconstrained oracle at all budgets, pairwise reader-risk ordering is not
portable. Thus a favorable oracle frontier cannot be promoted into a risk
certificate or a usable acquisition method.

Decision: `REJECT_N60C_METHOD_IDENTITY`. Gates B and D pass; A and C fail. The
finite correction class, base functional, score, and thresholds are closed with
no follow-up sweep. An independent validator retrained all hypotheses, re-solved
all 76 condition optima and 380 set objectives, and reproduced every condition,
quota, metric, objective, and input hash with zero errors.

Canonical artifacts:

```text
analysis/n60c_{claim_evidence_audit,closest_work_boundary,thesis_gate}_20260713.md
analysis/n60c_experiment_authorization_20260713.md
analysis/n60d_reuse_price_20260713.{md,json}
analysis/n60d_reuse_price_20260713_{sets,cells,budgets,frontier}.csv
analysis/n60d_reuse_price_validation_20260713.json
src/reuse_price_frontier.py
scripts/{diagnose,validate}_n60d_reuse_price.py
papers/n60/
```

---

## N61 Standard Linear-Reader Separation

N61 removes the main artificial-theory objection without broadening the
empirical claim. For every audit budget `B >= 1`, desired gap `G > 0`, and fixed
ridge penalty `lambda >= 0`, a `2B`-point finite pool has a unique
discovery-optimal failure set. Under conventional ridge with an unpenalized
intercept, that set fits `(a,beta)=(0,0)` and has uniform deployment risk `M^2`,
while a same-budget representative set fits `(M,0)` and has zero risk. Choosing
`M > sqrt(G)` gives an arbitrary additive gap. A no-intercept sensitivity has
gap `M^2(1+2 lambda)/(1+lambda)^2`, which can also exceed any fixed `G`.

Twenty-three executable tests cover multiple budgets, gaps, penalties,
intercept conventions, exact unique-optimum combinatorics, and actual sklearn
Ridge fits. The theorem remains a worst-case standard-reader construction, not
a necessary-and-sufficient characterization or learner-independent
impossibility theorem.

The manuscript claim audit then repaired four scope hazards: nested pools are
called model--pool units; reported decision separation is qualified; physical
interventions support only the audit premise; and the six-reader statement is
bound only to the fixed worst-support selections. The final PDF has SHA-256
`78704c076c2c7c37cb2b1f7f490e29d17dce04f62180aab3af0bd1e159a6c5ab`, eight
pages, no overfull or unresolved-reference warnings, and `References` as the
first page-8 text.

Canonical artifacts:

```text
analysis/n61_linear_reader_separation_20260713.md
analysis/n61_manuscript_claim_audit_20260713.md
scripts/test_n61_linear_reader_separation.py
theory_proofs.md
aaai2027/paper.{tex,pdf}
```

---

## N62 Reader-Aware Linear Alignment Characterization

For a noiseless, well-specified no-intercept ridge reader with selected
information `A_S=X_S^T X_S`, deployment covariance `Sigma`, and target `theta`,
N62 derives the exact positive-penalty risk

```text
R_lambda(S) = lambda^2 theta^T (A_S+lambda I)^(-1)
              Sigma (A_S+lambda I)^(-1) theta.
```

When all compared information matrices and `Sigma` share an eigenbasis, each
direction contributes

```text
sigma_k theta_k^2 [lambda/(a_S,k+lambda)]^2.
```

This yields two non-tautological consequences. First, coordinatewise information
dominance on every direction with positive deployment-target energy is a
sufficient correction-alignment condition. If every false candidate dominates
every valid candidate in those directional loadings, the unique failure set is
both discovery- and correction-optimal. Second, omitting one relevant direction
that a representative set covers produces exact gap
`sigma_k theta_k^2 {1-[lambda/(a+lambda)]^2}`. N61's no-intercept formula is the
all-coordinate special case.

The characterization passes 37 focused tests against sklearn Ridge, singular
minimum-norm solves, diagonal spectra, zero-mass/zero-target directions, the
comonotonic exchange argument, and the N61 recovery. It is scoped to the named
linear class and does not imply a universal learner order or successful
portable acquisition method.

Canonical artifacts:

```text
analysis/n62_linear_alignment_characterization_20260713.md
analysis/n62_manuscript_integration_audit_20260713.md
src/linear_alignment.py
scripts/test_n62_linear_alignment_characterization.py
theory_proofs.md
aaai2027/paper.{tex,pdf}
```

---

## N63--N64 Strict Review and Theory-Flow Freeze

Three reviewer emphases agree that N62 is a substantive mechanism upgrade but
not standalone algorithmic novelty. The standard ridge algebra is established;
the paper's contribution is the same-label discovery--correction conflict, its
unique-optimum separation, reader-relevant directional explanation, and the
registered failure of two natural support responses. The objective review
scores novelty 8.2/10, technical soundness 8.9/10, empirical evidence 8.8/10,
and algorithmic contribution 5.8/10. The remaining ceiling is a successful
portable policy or genuinely real acquisition-ranking domain, neither of which
can be manufactured from sealed folds.

N64 tested two full-formula placements and rejected both when float order broke
the page contract. The retained layout gives a mechanism summary immediately
after Proposition 1 and the exact identity in Discussion. Pages 3, 6, 7, and 8
were rendered and inspected. The final PDF SHA-256 is
`25ee686149644680028c601488fc5e12e5d3381769505e62b01e9144fb93fd80`; it has
eight pages, no overfull or unresolved-reference warnings, a complete page-7
conclusion, and References first on page 8.

Canonical artifacts:

```text
analysis/n63_post_n62_strict_review_20260713.md
analysis/n63_final_decision_20260713.md
analysis/n64_theory_flow_audit_20260713.md
aaai2027/paper.{tex,pdf}
```

Decision: `FREEZE_SCOPED_MANUSCRIPT`. No new experiment or method branch is
authorized without genuinely new evidence or a concrete external objection.

---

## Paper-Facing Evidence Ledger

| ID | Claim | Evidence | Status |
|---|---|---|---|
| C1 | Forecasting accuracy is not intervention competence. | Minimal 4090 Figure 1 smoke plus Chronos tiny h24 show high-F/low-I and high false intervention claims on synthetic traps. | supported for synthetic P0 |
| C2 | Forecast-intervention gaps are systematic across trap families. | 9-config 4090 trap sweep shows stable failures: regime_switch, delayed_effect, common_driver, and proxy_variable. | supported for synthetic traps |
| C3 | Active probes expose false intervention claims faster than random and calibrated probes can reduce them. | ACST exposure curve plus gated repair curve; sensitivity sweep keeps ACST/ACST-diverse selected false-claim rates at 0.800-1.000 across small budgets, while random is 0.317-0.483. Calibrated repair is positive but random remains a strong baseline. | supported for synthetic P0 |
| C4 | Representations help only after causal probes, or fail cleanly. | TCN representation probe validates multivariate testing; naive probes fail on zero-effect traps, while gated repair fixes most false claims across a 9-config sweep. | calibrated repair supported |
| C5 | Existing baselines own different evidence types. | Competitor hook separates observational graph claims from forecast, effect, trajectory, exposure, and repair claims. | lightweight hook supported |
| C6 | A stronger pooled multivariate Transformer still separates forecast and intervention evidence. | Pooled Transformer 4090 runs: seed 0 direct false-claim rate 0.497, seed 1 direct false-claim rate 0.743; gated repair false-claim rate 0.000 in both. | supported for synthetic TSFM-adjacent baseline |
| C7 | Calibrated repair has a mechanism-OOD boundary. | Leave-one-trap-out pooled Transformer: gated false-claim rate remains 0 on proxy/delayed/seasonal but fails completely on held-out regime_switch; the targeted diagnostic shows the failure is a missed-large-effect boundary that improves with regime-specific labels. | supported as boundary condition |
| C8 | A larger external Chronos model improves forecasting but still fails on unseen intervention mechanisms. | Chronos small: average forecast error 0.6159, false-claim rate 0.225; regime_switch false-claim rate 1.000 and do-error 9.8403. | supported for univariate external TSFM |
| C9 | Calibrated repair is sensitive to intervention-amplitude shift. | Pooled Transformer amplitude OOD: gated false-claim rate rises from 0 at scale 1.0 to 0.047/0.207/0.210 at scales 0.5/1.5/2.0. | supported as calibration boundary |
| C10 | Budgeted target-amplitude labels partially recover calibration under amplitude shift. | Amplitude label efficiency: ACST-contrast reaches false-claim rates 0.100/0.097 at scales 1.5/2.0 with 80/40 target labels, and 0.077/0.073 with 320 labels. | supported for synthetic amplitude shift |
| C11 | Forecast-intervention separation survives synthetic dimensional scaling. | Dimension-augmented FI-Bench: direct false-claim rates 0.720/0.573 at dims 8/12; gated repair rates 0.000/0.013. | supported for controlled distractor dimensions |
| C12 | Forecast-intervention separation appears in an external paired counterfactual-scenario case. | EpiCF single-policy held-out counties across two split/training-seed runs: pooled Transformer direct forecast error 0.443 but counterfactual scenario error 0.831 and false-claim rate 0.308; probe repair reduces false claims to 0.125-0.173. | replicated for ABM-calibrated external scenario, not real same-history do |
| C13 | External probe labels help, but naive active selection does not automatically transfer. | EpiCF probe-budget curve: random 3 probe counties reduce false claims from 0.320 to 0.249-0.261, while active_direct_claim at 3 counties is worse than direct for gated repair. | supported as external active-selection boundary |
| C14 | External active selection is selector- and split-sensitive. | EpiCF selector refinement: feature-diverse active selection wins strongly at 3/5 probe counties on seed0 (false claims 0.131/0.118) but fails at the same budgets on seed1 (0.374/0.455). | supported as an external active-selection boundary |
| C15 | ACST acquisition is robust for exposure but not a universal low-budget repair rule. | ACST sensitivity sweep over epsilon and diversity/risk weights: exposure remains high across settings, but repair needs contrastive/diverse selection or enough labels; pure ACST budget-20 false-claim rate ranges from 0.195 to 0.650. | supported as a selection-boundary condition |
| C16 | Mechanism-specific labels can repair the held-out regime-switch boundary. | Regime-switch diagnostic across two training seeds and a shifted data split: LOTO gated repair predicts zero effect and has false-claim rate 1.000; adding random 20/40/80 regime labels reduces gated false claims to 0.100/0.050/0.011, 0.089/0.022/0.006, and 0.083/0.039/0.028; in-family full coverage reaches 0.000. | replicated for synthetic regime_switch |
| C17 | The zero false-claim gated row is not only a default-threshold artifact, but it remains threshold-sensitive. | Gate/threshold diagnostic on held-out seeds 120:180: direct false rates remain high across thresholds 0.10/0.20/0.50 (0.923/0.813/0.643), gated false rates are 0.200/0.000/0.000, and gate ROC-AUC/AP are 1.000 for default nonzero-effect labels. | supported with explicit sensitivity boundary |
| C18 | Stronger exposure selectors reinforce that exposure and repair are different objectives. | ACST-frontier selects false claims at 1.000/1.000/1.000/0.975 for budgets 5/10/20/40 versus random 0.467/0.433/0.483/0.317, but it is not the best low-budget repair selector at budget 20. | supported as exposure/repair separation |
| C19 | The forecast-intervention gap is not tied to one edited-context rollout interface. | Rollout ablation: final-edit false claims rise from 0.263 to 0.813 as alpha increases from 0.25 to 1.0; persistent target override yields false rates 0.933-0.950 with do-error about 3.09-3.11. | supported for pooled Transformer rollout variants |
| C20 | A true multivariate pretrained TSFM also shows the intervention gap on FI-Bench. | Moirai R-small via HF mirror on seeds 0:40: average forecast/do/effect/false are 0.873/2.683/1.986/0.200; regime_switch has forecast error 0.938, do-error 9.826, and false-claim rate 1.000. | supported for external multivariate pretrained TSFM |
| C21 | Budgeted false-claim discovery and repair can prefer different labels. | N27 suite shows high discovery yield but low-budget repair failures; its severity oracle uses effect-error tie-breaking and is not a neutral oracle. | qualified precursor; superseded by C22 |
| C22 | Discovery-optimal failure-only labels remain poor claim-correction data after random, diverse, and mechanism-stratified tie-breaking on a disjoint pool. | N28 gate: all false-oracle variants discover 20/20 and 40/40 failures, but repair false rates remain 0.269-0.383 for coverage-aware variants versus 0.002-0.017 for representative labels. Continuous do-error gaps are smaller. | supported on one forecaster/pool; requires hierarchical replication |
| C23 | The discovery--claim-correction frontier replicates across forecaster seeds and nested model--pool units, and BICD is not competitive. | N29: 5 forecasters x 10 pools with hierarchical bootstrap. Posterior-diverse saturates low-budget discovery, representative labels minimize repair risk, and k-center forms a middle frontier. BICD is Pareto-dominated at 3/4 budgets. | replicated synthetic result; method pivot supported |
| C24 | A logged search/coverage allocation family exposes controllable, reproducible discovery--correction tradeoffs, but propensity weighting is not itself the source of the gain. | N30: 5 forecasters x 10 pools. The 50% allocation is deployable-Pareto at B=5/10/20 and 75% at B=10/20/40. Raw IPW fails ESS; clipped versus unweighted paired intervals cross zero. N34 calibration rejects every fixed allocation under the all-budget risk gate. | replicated characterization result; method-novelty claim deleted |
| C25 | Nearly identical observational forecasting performance can coexist with sharply different intervention claims on a real physical system. | N31 Causal Chambers: three seeds have held-out walk MSE 0.01547-0.01569 versus persistence 0.02856, but predicted intake-RPM effects range from -0.849 to +0.222 for a measured +1.354 response; false-claim rates range from 1.000 to 0.000. | replicated across three initializations and five physical configurations; pre-steady-state response, not individual counterfactual |
| C26 | Discovery and correction objectives admit an arbitrary finite additive separation without a tie-breaking loophole. | N33 explicit 2B-point construction has a unique discovery optimum with risk M^2 and a same-budget representative set with zero risk; executable enumeration tests pass. | fully proved for the specified finite construction and learner |
| C27 | No fixed dual-stream fraction satisfies the calibration-only all-budget correction-risk gate. | N34 five-model calibration: every 25/50/75% candidate exceeds k-center repair false rate by more than 0.02 at B=10; 75% also fails at B=20. | preregistered negative method result; no post-hoc retuning |
| C28 | Physical intervention instability repeats on an independent observational walk split. | N36: seeds 3/4 beat persistence and are within 1.2x of best held-out MSE, yet current predicted effects differ by 1.349; all three seeds have current/RPM mean effect error above 0.50 and predict the wrong RPM sign on average. | independent walk-split replication; seed 5 excluded from observational-equivalence claim |
| C29 | The discovery--correction conflict survives a standard budget-aware nonmyopic active-search baseline. | N35 full-candidate ENS over 5 models x 10 untouched pools nearly saturates discovery and dominates fixed posterior search, but at B=20 has +5.38 discoveries and +0.330 repair false-claim rate versus k-center. | confirmed hierarchical result; ENS is a baseline, not the proposed method |
| C30 | Locked ICAS does not transfer its all-budget correction-risk control to EpiCF without retuning. | N43 corrected official policy encoding, 5 disjoint test folds x 3 model seeds: discovery gains over k-center are +1.67 to +8.40 with all intervals above zero, but false-claim excess exceeds +0.02 at B=5/10/40. Pure A-optimal also fails to improve external risk at those budgets. | preregistered external gate failed; ICAS scoped to FI-Bench and linear support diagnosed |
| C31 | The closest adaptive uncertainty/coverage baseline does not eliminate the discovery--correction conflict, but it removes a strong ICAS novelty claim. | N44 5x3 single-policy collision grid: failure-mass herding discovers significantly more than ICAS at B=20/40, while ICAS corrects better at B=10/20; neither dominates on both utilities. | collision unresolved; generic informative--representative novelty prohibited |
| C32 | Worst-support radius control also fails to transfer as an all-budget correction certificate under interacting policies. | N45 untouched EpiCF multi-policy 5x3 grid: RCAS gains +1.53 to +28.53 discoveries over policy-k-center with all intervals above zero, but exceeds pooled/worst-policy risk gates at high budgets, worsens RMSE at all budgets, and is dominated by failure-mass herding at B=120. | preregistered external negative result; selector development frozen |
| C33 | The external correction conflict is not a gated-ridge artifact, but it remains learner-dependent. | N48 exact replay of 240 N45 selected-key sequences across six readers: five meet the locked conflict rule; tree and 5-NN RMSE gaps are significantly positive at multiple budgets, while radius 1-NN helps at low budgets and reverses significantly at B120. | preregistered post-confirmation sensitivity; not a fresh external confirmation |
| C34 | One-step radius feasibility need not preserve a terminal certificate. | A finite one-dimensional construction with reference support {0,10,20}, candidates {0,10,11,20}, B=3, and kappa=1.5 admits query 11 at the first gate but leaves no zero-radius completion. | proved as a prefix-extendibility counterexample; no efficient lookahead algorithm claimed |
| C35 | The N45 discovery ranking is not driven by one EpiCF fold, and N48 discovery gains survive simultaneous reader-by-budget correction. | N51: all five leave-one-fold-out analyses retain positive discovery at every budget and retain support failure; max-deviation intervals over 24 N48 cells exclude zero for all six readers at B30/B60/B120. Risk and RMSE cells do not exclude zero simultaneously. | post-confirmation fold/simultaneous sensitivity; five folds remain the inferential units |
| C36 | The EpiCF negative-result pattern is robust to removing scenario outcomes under official covariates, but not fully robust to removing simulator states. | N50: all single/multi discovery intervals are positive under `official_covariates`; `deployment_factual` preserves all multi-policy intervals but only the B40 single-policy interval. All support families retain at least one failed all-budget control. | frozen feature sensitivity; partially robust, not deployment-robust or independent confirmation |
| C37 | A genuinely independent dynamic intervention-response domain can support a nontrivial active-audit ranking and held-out correction protocol. | N52: the final deterministic Interfere construction has five disjoint four-system outer units and exactly 100/100/100 development, pool, and test candidates per unit; all 1,500 responses are finite, unique, repeatable, and nontrivial, while two frozen-reader pilots have nonconstant false-claim labels. | feasibility supported; no successful-method claim until N53/N54 |
| C38 | Exact prefix-completion certificates guarantee terminal coverage and group feasibility, but they do not guarantee reader or correction stability. | N53: 19 completed ResComp/VAR cells have zero completion, terminal, hidden-label, or exact-radius violations. ResComp fails one frozen reader cell and leaves the formal method gate unevaluable; complete VAR sensitivity fails discovery retention, all-budget correction control, and three-budget Pareto comparison. | preregistered development negative; no N54 and no successful CP-ENS claim |
| C39 | A terminal certificate tied directly to a nonlinear correction partition still does not guarantee stable correction from outcome-adaptively selected labels. | N55 retrospective replay: all 76 proposed selections have zero support/fallback/hidden-label/UNKNOWN violations and positive discovery gains over static completion, but ResComp and VAR both fail pooled/worst-risk or effect-MAE gates. | retrospective mechanism falsification; no fresh confirmation or successful method claim |
| C40 | Same-family scalar-effect learnability does not imply transfer of an effect or residual reader across distinct dynamic-system families. | N56 leave-one-generator-family-out diagnosis: frozen source-only false risk is 0.851/0.884 and mean worst-family risk is 1.000 for ResComp/VAR; even all-25-label residual oracles miss the VAR attainability gate. | retrospective representation falsification; acquisition not authorized |
| C41 | A target-unit group offset is still too weak, while the first viable diagnostic calibration requires a shared claim slope plus group intercepts. | N56B full-pool oracle: primary group-median offset false risk 0.449/0.472; non-primary shared-affine sensitivity 0.079/0.080 for ResComp/VAR with five parameters. | primary representation rejected; shared-affine result is post-hoc hypothesis generation only |
| C42 | A precision-preserving honest correction anchor can consume the entire low-budget query allocation before adaptive discovery begins. | N57 query-time scan: 7/19 B10 cells have no anchor with adaptive slack at 80% full-design G-efficiency, while all 19 pass at B20/B40/B80. No outcome metric was inspected. | exact design-feasibility boundary; registered N57 four-budget method rejected |
| C43 | Honest sample insulation alone does not solve the shared-budget audit: discarding adaptive labels can dominate correction error, while a static affine design can itself be a strong failure-discovery policy. | N58 viewed-N53 replay: ResComp gains +0.77 to +2.53 discoveries but anchor-only MAE exceeds static by +1.08 to +1.35; VAR loses 0.40 to 1.00 discoveries and fails every risk/MAE gate. The all-selected diagnostic sharply lowers MAE but is not an honest rescue. | retrospective mechanism falsification; no fresh confirmation or successful method claim |
| C44 | The N58 failure is not repaired by a standard adaptive linear-model decorrelator and its discovery reversal is selection-side. | N59A immutable-order replay: W-Ridge fails ResComp B60/B80 worst-group gates and has worse absolute MAE than all-selected Ridge; candidate-only swaps beat static-only points on all ResComp budgets but lose on every VAR budget. | retrospective failure decomposition; W retained only as a baseline |
| C45 | A complete shared-affine information witness can control VAR correction while still losing discovery when its failure beliefs are misspecified. | N59B: all 76 DIWS runs pass exact information/prefix checks; VAR risk and MAE beat static at every budget, but discovery loses 1.0--2.2. ResComp gains 0.8--2.13 discoveries but fails risk and MAE gates. | retrospective mechanism falsification; certificate retained, 25-NN failure score rejected |
| C46 | Development labels can reject a poor geometric expert without identifying a failure score that preserves discovery across reader families. | N60A: development AP selects context in 19/19 cells; quota-matched gains over static are positive at all ResComp budgets but -2.2/-2.4/-2.6/-0.8 on VAR. | viewed-cache diagnosis; DIWS branch closed, no successful-method claim |
| C47 | The failed joint methods are not explained by an unavoidable lack of high-discovery reusable sets; score transfer and reader-certificate validity are separate bottlenecks. | N60D: primary-threshold oracle reuse retains 98.9--100% discovery, but estimated VAR retention is 85.7/87.3% at B20/B40 and F-condition--MAE concordance is only 0.481 on VAR. | globally solved viewed-cache diagnosis; F-design reset rejected, no method or fresh-data claim |
| C48 | Discovery and correction admit an arbitrary finite gap under a standard linear ridge reader, without a discovery tie. | N61: the unique failure-only optimum has risk `M^2`, the same-budget representative set has zero risk with an unpenalized intercept, and 23 tests verify multiple `B`, `G`, and `lambda` values plus no-intercept sensitivity. | exact standard-reader existence theorem; not learner-independent impossibility |
| C49 | In a well-specified shared-eigenbasis linear class, discovery and correction align under reader-relevant coordinatewise information dominance and separate when discovery omits a deployment-target direction. | N62 exact ridge-risk decomposition; comonotonic false/valid loading corollary; missing-direction gap; 37 focused tests recover sklearn and N61. | exact for the named linear class; not a nonlinear or misspecified-reader characterization |

---

## Canonical Output Policy

Paper-facing result files must be listed here before they enter any draft:

```text
outputs/<run_id>_server.json
outputs/<run_id>_server.md
analysis/paper_assets/<table_or_figure>.*
```

Current canonical assets:

```text
analysis/paper_assets/figure1_forecast_intervention_gap.png
analysis/paper_assets/table_fig1_minimal_by_model.csv
analysis/paper_assets/table_fig1_minimal_by_trap_model.csv
analysis/paper_assets/table_fig1_chronos_by_trap_model.csv
analysis/paper_assets/table_trap_sweep_summary.csv
analysis/paper_assets/table_representation_probe_ablation.csv
analysis/paper_assets/table_representation_probe_ablation_by_trap.csv
analysis/paper_assets/table_active_exposure_curve.csv
analysis/paper_assets/table_active_probe_repair_curve.csv
analysis/paper_assets/figure_active_stress_test_exposure_curve.png
analysis/paper_assets/figure_active_probe_repair_curve.png
analysis/paper_assets/table_calibrated_probe_repair_curve.csv
analysis/paper_assets/figure_calibrated_probe_repair_curve.png
analysis/paper_assets/table_competitor_graph_baselines.csv
analysis/paper_assets/table_competitor_graph_by_trap.csv
analysis/paper_assets/table_competitor_claim_types.csv
analysis/paper_assets/table_gated_repair_sweep.csv
analysis/paper_assets/table_gated_repair_sweep_by_trap.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_by_trap_model.csv
analysis/paper_assets/figure_pooled_transformer_4090_20260701_server_scatter.png
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_ci_by_trap_model.csv
analysis/paper_assets/table_acst_budget_v5_gated_soft_4090_20260701_server_ci_by_strategy_budget.csv
analysis/paper_assets/table_acst_budget_v5_gated_soft_4090_20260701_server_ci_by_strategy_budget_model.csv
outputs/epicf_external_4090_20260701_server_server.json
outputs/epicf_external_4090_20260701_server_server.md
analysis/paper_assets/table_epicf_external_4090_20260701_server_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_by_anchor_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_ci_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_ci_by_anchor_day_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_server_key_ci.csv
analysis/paper_assets/figure_epicf_external_4090_20260701_server_by_anchor.png
outputs/epicf_external_4090_20260701_seed1_server_server.json
outputs/epicf_external_4090_20260701_seed1_server_server.md
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_by_anchor_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_ci_by_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_ci_by_anchor_day_model.csv
analysis/paper_assets/table_epicf_external_4090_20260701_seed1_server_key_ci.csv
analysis/paper_assets/figure_epicf_external_4090_20260701_seed1_server_by_anchor.png
analysis/paper_assets/table_epicf_external_4090_20260701_replicate_summary.csv
outputs/epicf_probe_budget_4090_20260701_server_server.json
outputs/epicf_probe_budget_4090_20260701_server_server.md
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_4090_20260701_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_4090_20260701_server_curve.png
outputs/epicf_probe_budget_selectors_4090_20260701_server_server.json
outputs/epicf_probe_budget_selectors_4090_20260701_server_server.md
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_selectors_4090_20260701_server_curve.png
outputs/epicf_probe_budget_selectors_4090_20260701_seed1_server_server.json
outputs/epicf_probe_budget_selectors_4090_20260701_seed1_server_server.md
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_curve.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_by_strategy_budget_repeat.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_ci_by_strategy_budget_counties_model.csv
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_seed1_server_key_curve.csv
analysis/paper_assets/figure_epicf_probe_budget_selectors_4090_20260701_seed1_server_curve.png
analysis/paper_assets/table_epicf_probe_budget_selectors_4090_20260701_replicate_summary.csv
outputs/acst_sensitivity_4090_20260709_server_server.json
outputs/acst_sensitivity_4090_20260709_server_server.md
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_curve.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_curve_by_trap.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_exposure_curve.csv
analysis/paper_assets/table_acst_sensitivity_4090_20260709_server_exposure_by_trap.csv
outputs/regime_switch_diagnostic_4090_20260709_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_server_server.md
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_server_failure_types.csv
outputs/regime_switch_diagnostic_4090_20260709_seed1_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_seed1_server_server.md
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_seed1_server_failure_types.csv
outputs/regime_switch_diagnostic_4090_20260709_split1_server_server.json
outputs/regime_switch_diagnostic_4090_20260709_split1_server_server.md
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_rows.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_summary.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_split1_server_failure_types.csv
analysis/paper_assets/table_regime_switch_diagnostic_4090_20260709_three_run_summary.csv
outputs/gate_threshold_diagnostics_4090_20260709_server_server.json
outputs/gate_threshold_diagnostics_4090_20260709_server_server.md
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_false_threshold.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_false_threshold_by_trap.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_gate_threshold.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_gate_by_trap.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_effect_distribution.csv
analysis/paper_assets/table_gate_threshold_diagnostics_4090_20260709_server_gate_examples.csv
analysis/paper_assets/figure_gate_threshold_diagnostics_4090_20260709_server_gate_probabilities.png
outputs/acst_frontier_4090_20260709_server_server.json
outputs/acst_frontier_4090_20260709_server_server.md
outputs/acst_frontier_4090_20260709_server_server.json.gz
analysis/paper_assets/table_acst_frontier_4090_20260709_server_curve.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_curve_by_trap.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_exposure_curve.csv
analysis/paper_assets/table_acst_frontier_4090_20260709_server_exposure_by_trap.csv
analysis/paper_assets/figure_acst_frontier_4090_20260709_server_budget_curve.png
analysis/paper_assets/figure_acst_frontier_4090_20260709_server_exposure_curve.png
outputs/rollout_ablation_4090_20260709_server_server.json
outputs/rollout_ablation_4090_20260709_server_server.md
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_summary.csv
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_summary_by_trap.csv
analysis/paper_assets/table_rollout_ablation_4090_20260709_server_rows.csv
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.json
outputs/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_server.md
analysis/paper_assets/fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_scatter.png
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_model.csv
analysis/paper_assets/table_fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server_by_trap_model.csv
outputs/acst_principled_4090_20260709_n27_server_server.json
outputs/acst_principled_4090_20260709_n27_server_server.json.gz
outputs/acst_principled_4090_20260709_n27_server_server.md
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve_by_trap.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_by_trap.csv
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_budget_curve.png
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_exposure_curve.png
```
