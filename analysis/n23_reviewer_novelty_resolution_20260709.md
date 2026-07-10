# N23 Reviewer and Novelty Resolution

Date: 2026-07-09

This pass resolves the upgraded reviewer brief in `analysis/review_upgrade_20260709.md`.

## Resolution Matrix

| Reviewer risk | Resolution | Status |
|---|---|---|
| Novelty looks like a known causal warning. | Reframed the paper as an intervention-claim audit/stress-test benchmark, not a new causal estimator. The abstract and introduction now state this explicitly. | resolved |
| Title overclaims time-series foundation models. | Changed the title from "Time-Series Foundation Models" to "Time-Series Forecasting Models" while retaining foundation-model motivation in the abstract/introduction. | resolved |
| No formal core. | Added a formal scaffold and non-identification claim: low observational forecast risk does not identify do-futures without structural assumptions. | resolved |
| ACST score looks ad hoc. | Added ACST-diverse details and connected the acquisition rule to the C15 epsilon/risk-weight sensitivity sweep. | resolved |
| Gated repair is opaque. | Added gate labels, features, logistic calibration, ridge probe, and soft probability scaling details. | resolved |
| Zero false-claim row looks suspicious. | Ran C17 gate/threshold diagnostic on 4090. Default threshold zero false survives the sweep at 0.20/0.30/0.50, while threshold 0.10 exposes a residual delayed-effect sensitivity boundary. | resolved |
| False-claim threshold may be arbitrary. | C17 reports thresholds 0.10/0.15/0.20/0.30/0.50 for direct, ridge, and gated probes. | resolved |
| Gate needs ROC/confusion analysis. | C17 reports gate ROC-AUC/AP = 1.000 and TP/FP/TN/FN at gate thresholds 0.25/0.50/0.75. | resolved with synthetic-split scope |
| Related work misses DiD/synthetic control/Granger. | Added Granger, difference-in-differences, and synthetic-control citations and positioning. | resolved |
| Synthetic scope and EpiCF scope can be overread. | Kept limitations and core table wording conservative: EpiCF is an external paired scenario, not real same-history do validation. | resolved |
| Page budget. | Final compiled PDF has 8 pages; page 8 begins with References. | resolved |

## New Experiment

Run:

```text
outputs/gate_threshold_diagnostics_4090_20260709_server_server.json
outputs/gate_threshold_diagnostics_4090_20260709_server_server.md
```

Key readout:

```text
Direct false rates at thresholds 0.10/0.20/0.50: 0.923 / 0.813 / 0.643
Ridge false rates at thresholds 0.10/0.20/0.50: 0.690 / 0.543 / 0.340
Gated false rates at thresholds 0.10/0.20/0.50: 0.200 / 0.000 / 0.000
Gate ROC-AUC / AP: 1.000 / 1.000
Gate confusion at thresholds 0.25/0.50/0.75: TP=60, FP=0, TN=240, FN=0
```

Interpretation:

```text
The gate is not presented as a universal causal solution. It is presented as a
transparent calibration diagnostic in synthetic FI-Bench. The stricter 0.10
false-claim threshold exposes residual delayed-effect sensitivity, which is now
visible in the paper rather than hidden.
```

## Residual Scope

No remaining P0 reviewer issue is unresolved for the current AAAI framing.

The remaining upgrades are optional upper-bound work:

```text
1. Add a true pretrained multivariate TSFM only if dependencies and weights are reliable.
2. Add edited-context rollout variants only if the paper is reframed around rollout mechanics rather than audit protocol.
3. Add a real observed-intervention dataset only if defensible paired intervention outcomes exist.
```
