# Experiment Report

> Last updated: 2026-07-09  
> Scope: completed results that are useful for paper claims, experimental decisions, or reproducibility.  
> Rule: unfinished work belongs in `NEXT_STEPS.md`; chronology belongs in `analysis/reproduction_log.md`.

---

## Current Paper State

Current working title:

```text
A Forecast Is Not an Intervention:
Active Causal Stress-Testing of Time-Series Forecasting Models
```

Current thesis:

```text
Forecasting accuracy is not intervention competence. The paper audits whether
time-series forecasting models, including foundation-model-style interfaces,
can make false intervention claims even when observational forecasts are
accurate.
```

Current status:

```text
Paper-facing evidence C1--C21 is complete for the current AAAI method-upgrade
framing. The latest addition is a principled budgeted intervention-claim
discovery suite that separates false-claim exposure from downstream repair. The
compiled paper target remains 8 pages, with References beginning on page 8.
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
| C21 | Budgeted false-claim discovery and repair are distinct active objectives. | Principled N27 suite: ACST-product/BICD/BICD-diverse reach exposure false-claim rates 1.000 through budgets 20-40 while random is 0.325-0.520; oracle-false and aggressive exposure selectors are poor repair selectors, but BICD-diverse/BICD-adaptive recover held-out false-claim rates to 0.015/0.020 at budget 40. | supported as method-level exposure/repair separation |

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
