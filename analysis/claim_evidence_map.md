# Claim-Evidence Map

> Last updated: 2026-07-01  
> Scope: AAAI_3 blueprint and future manuscript claims.  
> Rule: every major claim must point to a server result, theorem sketch, paper asset, or be marked unsupported.

---

## Abstract / Introduction Claims

| Claim | Required evidence | Status |
|---|---|---|
| Forecasting accuracy is not intervention competence. | Minimal 4090 smoke: 1000 rows, 57 high-F/low-I trajectory examples, 183 high-F/high-effect-error examples. Chronos tiny h24: regime false-claim 1.000 and overall false-claim 0.255. | supported for synthetic P0 |
| Forecast-intervention gaps are systematic rather than cherry-picked. | 9-config 4090 trap sweep across horizon/noise: regime_switch and delayed_effect are stable trajectory failures; common_driver/proxy are stable effect-level false-claim families. | supported for synthetic traps |
| Existing TSFM forecasting benchmarks do not test intervention claims. | Literature review of Chronos, TimesFM, Moirai, MOMENT evaluation targets. | supported as positioning |
| CausalTimePrior/LCM are direct opponents but do not answer this exact audit question. | Related-work table separating causal FM training from TSFM stress testing. | supported as positioning; needs careful writing |
| Active probes can expose false intervention claims under a small budget. | ACST exposure curve: active strategies select false claims at 0.762-1.000 for B=5..80, versus random 0.317-0.483. | supported for synthetic P0 |
| Calibrated probes can reduce false intervention claims after active stress testing. | Soft gated repair curve plus 9-config robustness sweep. False claims remain low across horizon/noise settings; random remains a strong repair baseline. | supported for synthetic P0 |
| Representations reduce probe count once intervention data is introduced. | Multivariate representation-probe server run exists; naive ridge probe fails on zero-effect traps, while gated repair fixes most false claims across a 9-config sweep. | supported with calibration |
| FI-Bench evaluates forecast-intervention separability, not just graph recovery. | Implemented generator with five trap labels, paired observational/do futures, Chronos wrapper, and trap sweep. | supported for synthetic P0 |
| Observational graph baselines answer a different claim type than FI-Bench intervention fidelity. | Competitor hook with PCMCI-ParCorr and DYNOTEARS: DYNOTEARS is strong for graph recovery, while FI-Bench separately evaluates effect and do-trajectory fidelity. | package-level graph hooks supported |

---

## Claims To Avoid

| Avoided claim | Reason |
|---|---|
| TSFMs do not understand causality. | Too broad; only specific intervention claims can be audited. |
| Forecasting models are unsafe for deployment. | Deployment depends on task, intervention support, and validation protocol. |
| FI-Bench is more realistic than CausalTime or CausalTimePrior. | The intended distinction is stress-test target, not generic realism. |
| ACST is a new general active causal discovery method. | Active causal discovery is prior art; ACST is for TSFM stress testing. |
| Synthetic paired interventions prove real-world causality. | Synthetic traps provide ground truth; semi-real studies only show relevance. |

---

## Evidence Assets

Current:

```text
idea_blueprint.md
papers/paper_index.csv
papers/literature_review.md
papers/references.bib
outputs/fig1_minimal_4090_20260701_server_server.json
outputs/fig1_minimal_4090_20260701_server_server.md
analysis/paper_assets/fig1_minimal_4090_20260701_server_scatter.png
analysis/paper_assets/figure1_forecast_intervention_gap.png
analysis/paper_assets/table_fig1_minimal_by_model.csv
analysis/paper_assets/table_fig1_minimal_by_trap_model.csv
outputs/fig1_tsfm_chronos_tiny_4090_20260701_server_server.json
outputs/fig1_tsfm_chronos_tiny_4090_20260701_server_server.md
outputs/fig1_tsfm_chronos_tiny_h24_4090_20260701_server_server.json
outputs/fig1_tsfm_chronos_tiny_h24_4090_20260701_server_server.md
analysis/paper_assets/table_fig1_chronos_by_trap_model.csv
analysis/paper_assets/table_trap_sweep_summary.csv
outputs/representation_probe_4090_20260701_server_server.json
outputs/representation_probe_trapfeat_ridge10_4090_20260701_server_server.json
analysis/paper_assets/table_representation_probe_ablation.csv
analysis/paper_assets/table_representation_probe_ablation_by_trap.csv
outputs/acst_budget_v4_exposure_4090_20260701_server_server.json
outputs/acst_budget_v5_gated_soft_4090_20260701_server_server.json
analysis/paper_assets/table_active_exposure_curve.csv
analysis/paper_assets/table_active_probe_repair_curve.csv
analysis/paper_assets/figure_active_stress_test_exposure_curve.png
analysis/paper_assets/table_calibrated_probe_repair_curve.csv
analysis/paper_assets/figure_calibrated_probe_repair_curve.png
outputs/competitor_pcmci_dynotears_4090_20260701_server_server.json
analysis/paper_assets/table_competitor_graph_baselines.csv
analysis/paper_assets/table_competitor_graph_by_trap.csv
analysis/paper_assets/table_competitor_claim_types.csv
analysis/paper_assets/table_gated_repair_sweep.csv
analysis/paper_assets/table_gated_repair_sweep_by_trap.csv
```

Needed:

```text
semi-real case study or boundary statement
```

---

## Reviewer Questions

| Reviewer question | Planned answer | Status |
|---|---|---|
| Is this just a synthetic benchmark? | No; the benchmark is organized around the falsifiable forecast-intervention gap. | needs Figure 1 |
| Did CausalTimePrior already solve this? | CausalTimePrior trains causal foundation models; we audit forecasting FMs and active probes. | literature supported; experiment pending |
| Why use TSFMs if causal models exist? | TSFMs are already used as general time-series representations; the paper tests which claims they support. | conceptual |
| Does low forecast error ever imply causal adequacy? | Not generally; the paper will show counterexamples and claim ladder boundaries. | needs evidence |
| Is active probing necessary? | Yes for exposure: active selection finds false do-claims much faster than random. For repair, gating is necessary; active-diverse is competitive with or better than random in several budgets. | supported with careful wording |
| Are graph-discovery baselines enough? | No for this claim: DYNOTEARS is a strong graph baseline, but graph recovery is a different evidence axis from intervention-effect and counterfactual-trajectory fidelity. | PCMCI/DYNOTEARS hook supported |
