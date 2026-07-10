# Claim Audit 2026-07-09

Scope: current `aaai2027/paper.tex` after the 8-page layout pass.

Reviewer stance: challenge every substantive paper-facing claim, check whether
the paper itself answers the challenge, then check `experiment_report.md` and
`analysis/paper_assets/` for unused evidence. If evidence exists, the paper was
patched; otherwise the issue was moved to `NEXT_STEPS.md`.

---

## Claim Audit Table

| ID | Paper claim | Strict reviewer challenge | Existing support | Action taken |
|---|---|---|---|---|
| A1 | Time-series foundation models are evaluated mainly by observational forecasting, while some downstream uses are intervention-facing. | Is this just a broad motivation rather than an evidenced claim? | Related work cites Chronos, TimesFM, Moirai, MOMENT and causal sequence papers. | Kept as positioning; no empirical overclaim added. |
| A2 | A model may forecast well but make wrong do-intervention claims. | Is this obvious or only a slogan? | FI-Bench, pooled Transformer, Chronos, and EpiCF rows show low forecast error with high do/effect/false-claim error. | Kept; seed replicate and CI were added to strengthen the main neural readout. |
| A3 | FI-Bench separates forecast, effect, trajectory, graph, exposure, and repair claim types. | Does the paper define each claim type clearly enough? | Metrics section and evidence-axis table define forecast, do-trajectory, effect, false do-claim, and graph recovery. | Kept. No new experiment needed. |
| A4 | ACST selects probes likely to expose false do-claims. | What is the acquisition score? Without a formula this is under-specified. | `src/evaluate_acst_budget.py` uses `abs(pred_effect)/(forecast_error + 0.05)`. | Added the ACST acquisition equation to the Method section. |
| A5 | Calibrated repair converts limited intervention labels into lower false-claim rates. | Is repair being conflated with active selection, and is random also strong? | ACST exposure curve, gated repair curve, and sweep show active exposure is strong while random is a strong repair baseline. | Kept careful wording; evidence map states non-claim about invariant repair. |
| A6 | Classical forecasters, Chronos, and pooled Transformer show forecast-intervention gaps. | Is the pooled Transformer a single-seed artifact? | Training-seed replicate: direct false-claim rates 0.497 and 0.743; gated false-claim rate 0.000 in both. | Added replicate and main-seed CI sentence in the Forecasting subsection. |
| A7 | The pooled Transformer is the strongest forecasting baseline. | Table shows Ridge VAR forecast error is slightly lower than the pooled Transformer. | Experiment report says pooled Transformer is the strongest TSFM-adjacent neural result, not uniformly lowest forecast RMSE. | Rewrote as "strongest neural audit baseline" with forecast error comparable to Ridge VAR. |
| A8 | Chronos small provides external TSFM evidence. | Does a univariate wrapper support a broad TSFM claim? | Chronos small has forecast 0.616, do 2.439, false 0.225; limitations already state wrapper scope. | Kept bounded; no broad TSFM-general claim added. |
| A9 | ACST/gated-repair curves support the method. | Are Figure 2 curves from the same model as Table 1 pooled Transformer? | Code shows the budget curves use the multivariate TCN representation-probe configuration. | Added setup sentence separating ACST budget curves from the pooled Transformer readout. |
| A10 | Gated repair robustness holds over nine horizon/noise settings. | Does the paper show enough evidence for the sweep? | Table 2 summarizes mean/max false and mean do; experiment report has full by-trap sweep. | Kept compact table; no page budget for full sweep. |
| A11 | Mechanism holdout exposes a regime-switch boundary. | Is this hidden as a negative result? | LOTO table and Figure 3 report regime-switch failure directly. | Kept. |
| A12 | Amplitude shift breaks calibration and target-amplitude labels partly repair it. | Are the label budgets and failure rates real? | Label-efficiency summary gives 80/40 labels for false <= 0.10 and 320 labels for 0.077/0.073. | Kept in boundary figure/text; no extra table added. |
| A13 | Dimension-augmented FI-Bench shows the gap is not a four-variable artifact. | What exactly are the added dimensions? | Experiment report says AR noise, outcome proxies, mixed target/outcome proxies, and seasonal signals. | Added this protocol detail to the boundary paragraph. |
| A14 | EpiCF direct rollout has better factual forecast than persistence but worse counterfactual/effect errors. | The paper references persistence but did not show it. | EpiCF mean persistence row exists in `table_epicf_external_4090_20260701_replicate_summary.csv`. | Added mean persistence row to the EpiCF table. |
| A15 | External active selection is selector- and split-sensitive. | Is this supported by more than one split? | EpiCF selector replicate: feature-diverse wins at low budgets on seed0 but fails at same budgets on seed1. | Kept as boundary claim. |
| A16 | DYNOTEARS is strong at graph recovery but graph recovery is a different evidence axis. | Does this unfairly imply graph baselines are weak? | Table 5 reports DYNOTEARS correct rate 0.954 and false-edge 0.006; text says graph baselines answer a different claim type. | Kept; evidence map explicitly says graph baselines are not weak or irrelevant. |
| A17 | Synthetic paired interventions are sufficient for the current empirical case. | Does this prove deployment validity? | Limitations state EpiCF is ABM-calibrated and not observed same-history do validation. | Kept bounded; unresolved real intervention evidence moved to NEXT. |

---

## Paper Patches Made

1. Added the ACST acquisition equation.
2. Corrected "strongest forecasting baseline" to "strongest neural audit baseline."
3. Added pooled Transformer training-seed replicate and main-seed false-claim CI.
4. Clarified that ACST budget curves use the multivariate TCN representation-probe configuration.
5. Added dimension-augmentation protocol detail.
6. Added the EpiCF mean persistence row.
7. Updated the reviewer-facing evidence map to mention the second training seed.

---

## Remaining Reviewer Risks

These are not solved by existing evidence and were moved to `NEXT_STEPS.md`.

1. ACST acquisition sensitivity: the denominator constant `0.05` and diversity
   weighting are not sensitivity-tested in the paper.
2. Large multivariate pretrained TSFM evidence: current evidence is a pooled
   Transformer TSFM-adjacent baseline plus univariate Chronos small.
3. Causal foundation-model baselines: CausalTimePrior / Large Causal Models are
   positioned in related work, but not directly run as baselines.
4. Real observed intervention data: EpiCF is ABM-calibrated paired-scenario
   evidence, not observed same-history intervention validation.
5. Reproducibility appendix: main paper contains method essentials, but compact
   hyperparameters and full protocol details may need supplement space.
