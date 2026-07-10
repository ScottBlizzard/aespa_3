# Manuscript Skeleton

> Working title: A Forecast Is Not an Intervention: Active Causal Stress-Testing of Time-Series Foundation Models
> Last updated: 2026-07-01

---

## Core Thesis

Forecasting accuracy, observational graph recovery, intervention-effect fidelity,
and counterfactual-trajectory fidelity are distinct evidence axes. FI-Bench and
ACST stress-test whether time-series forecasting models support intervention
claims, rather than treating low observational forecast error as causal evidence.

---

## Claim Ladder

| Level | Claim | Evidence | Status |
|---|---|---|---|
| C1 | Forecast error can separate sharply from do-trajectory and treatment-effect error. | `figure1_forecast_intervention_gap.png`, `table_fig1_minimal_by_model.csv`, Chronos h24 table. | supported for synthetic P0 |
| C2 | The gap is systematic across mechanism families, not a cherry-picked seed. | `table_trap_sweep_summary.csv`. | supported |
| C3 | Multivariate representations expose proxy/common-driver failures that univariate Chronos cannot test cleanly. | `table_representation_probe_ablation.csv`. | supported for TCN prototype |
| C4 | Active selection exposes false intervention claims faster than random. | `table_active_exposure_curve.csv`, `figure_active_stress_test_exposure_curve.png`. | supported |
| C5 | Calibrated gated probes can reduce false intervention claims after stress testing. | `table_calibrated_probe_repair_curve.csv`, `table_gated_repair_sweep.csv`. | supported with careful wording |
| C6 | Graph recovery is a different evidence axis from intervention fidelity. | `table_competitor_graph_baselines.csv`, `table_competitor_claim_types.csv`. | supported with PCMCI/DYNOTEARS hook |

Do not claim that TSFMs generally fail at causality, that ACST is a universal
active causal discovery algorithm, or that synthetic paired interventions prove
real-world causal validity.

---

## Figure And Table Plan

| Asset | Role In Paper | Main Message |
|---|---|---|
| `figure1_forecast_intervention_gap.png` | Figure 1 | Good observational forecasts can coexist with bad intervention trajectories/effects. |
| `table_trap_sweep_summary.csv` | Table 1 or appendix | Failures persist across horizon/noise and differ by trap family. |
| `table_fig1_chronos_by_trap_model.csv` | Figure 1 support / appendix | Chronos tiny fails strongly on regime-switch but not all traps. |
| `table_representation_probe_ablation.csv` | Table 2 | Naive representation probes repair some failures and create others. |
| `figure_active_stress_test_exposure_curve.png` | Figure 2 | Active strategies expose false do-claims much faster than random. |
| `figure_calibrated_probe_repair_curve.png` | Figure 3 | Gated repair suppresses false claims; random remains a strong repair baseline. |
| `table_gated_repair_sweep.csv` | Table 3 | Gated repair is robust over nine horizon/noise settings. |
| `table_competitor_graph_baselines.csv` | Table 4 | PCMCI/DYNOTEARS address graph recovery, a different axis from do-fidelity. |
| `table_competitor_claim_types.csv` | Related work table | Position FI-Bench/ACST against forecasting, graph discovery, causal FMs, and active causal discovery. |

---

## Section Outline

### Abstract

Message: Time-series foundation models are usually evaluated by observational
forecasting, but intervention claims require different evidence. We introduce
FI-Bench, show forecast-intervention gaps across synthetic traps and Chronos/TCN
prototypes, and propose ACST to actively expose and calibrate false do-claims.

Required evidence:

```text
Figure 1 gap
Chronos h24 result
ACST exposure curve
gated repair sweep
PCMCI/DYNOTEARS graph hook
```

### Introduction

1. Forecasting success is increasingly used as a proxy for temporal
   understanding, but intervention use cases ask a different question.
2. The intuitive failure is not just "correlation is not causation"; the
   paper quantifies how models can be right observationally and wrong under do.
3. FI-Bench creates paired observational/interventional futures across trap
   families so forecast, effect, trajectory, graph, exposure, and repair claims
   can be evaluated separately.
4. ACST actively selects probes that expose false do-claims and, with a
   calibrated gate, reduces false claims after limited intervention labels.
5. Contributions should be listed as benchmark/audit target, empirical finding,
   active exposure protocol, calibrated repair, and claim-type competitor map.

### Related Work

Organize by claim type, not by method name:

```text
time-series foundation models: Chronos, TimesFM, Moirai, MOMENT
temporal causal discovery: PCMCI, DYNOTEARS, TECDI, RealTCD
causal foundation models: CausalTimePrior, Large Causal Models
active causal discovery: active intervention design, Bayesian active causal discovery
counterfactual sequence modeling: CRN and related treatment-effect models
```

Use `table_competitor_claim_types.csv` to make the distinction explicit.

### Method

1. Define forecast error, do-trajectory error, effect error, false intervention
   claim, and forecast-intervention gap.
2. Define FI-Bench trap families and their paired observational/do futures.
3. Define edited-context rollout and why it is an audit protocol rather than a
   claim that models perform valid causal inference.
4. Define ACST exposure acquisition: select interventions where model forecasts
   imply risky do-claims.
5. Define calibrated gated repair: effect gate first, trajectory/effect probe
   second.

### Experiments

Experiment order:

```text
E1: Minimal FI-Bench gap with classical/neural forecasters
E2: Chronos tiny h24 wrapper
E3: trap sweep across horizon/noise
E4: multivariate TCN representation/probe ablation
E5: ACST exposure curve
E6: calibrated gated repair and robustness sweep
E7: PCMCI/DYNOTEARS graph hook
```

Each experiment should answer one reviewer question and end with a limitation.

### Limitations

1. Synthetic paired interventions are necessary for ground truth; they do not
   prove real-world causal validity.
2. Chronos is only used through a univariate wrapper, so TSFM-general claims
   require MOMENT/Moirai/TimesFM-style multivariate evidence.
3. The TCN representation is a prototype, not a foundation model.
4. DYNOTEARS is strong for graph recovery; FI-Bench is not claiming graph
   baselines are weak, only that graph recovery is a different evidence axis.
5. Gated repair depends on intervention labels and should not be described as
   causal certification.

---

## Reviewer-Facing Self-Review

| Dimension | Current Answer | Remaining Risk |
|---|---|---|
| Contribution | Clear audit target: forecast is not intervention. | Must avoid sounding like a slogan. |
| Writing clarity | Claim ladder separates forecast, graph, effect, trajectory, exposure, repair. | Need concise terminology in abstract/introduction. |
| Experimental strength | Synthetic P0 is broad: Chronos, TCN, ACST, PCMCI, DYNOTEARS, sweep. | Semi-real case still absent. |
| Evaluation completeness | Includes forecasting, graph, exposure, repair axes. | Full multivariate TSFM still absent. |
| Method soundness | Metrics use SCM-generated do futures and held-out seeds. | Gated repair should be framed as calibration, not certification. |

