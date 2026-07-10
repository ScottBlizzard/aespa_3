# NEXT_STEPS

> Last updated: 2026-07-09  
> Scope: unfinished work only. Completed results move to `experiment_report.md`.  
> Claim rule: every manuscript claim must point to evidence or be moved here.

---

## Current Gate

The project has been rewritten around:

```text
A Forecast Is Not an Intervention.
```

The initial empirical gate has passed for synthetic P0:

```text
outputs/fig1_minimal_4090_20260701_server_server.json
outputs/fig1_minimal_4090_20260701_server_server.md
outputs/fig1_tsfm_chronos_tiny_h24_4090_20260701_server_server.json
outputs/representation_probe_4090_20260701_server_server.json
outputs/representation_probe_trapfeat_ridge10_4090_20260701_server_server.json
outputs/pooled_transformer_4090_20260701_server_server.json
analysis/paper_assets/figure1_forecast_intervention_gap.png
analysis/paper_assets/table_trap_sweep_summary.csv
analysis/paper_assets/table_representation_probe_ablation.csv
analysis/paper_assets/table_active_exposure_curve.csv
analysis/paper_assets/table_calibrated_probe_repair_curve.csv
analysis/paper_assets/table_gated_repair_sweep.csv
analysis/paper_assets/table_competitor_graph_baselines.csv
analysis/paper_assets/table_pooled_transformer_4090_20260701_server_by_model.csv
```

The internal synthetic P0 story now has ten pillars:

```text
forecast-intervention gap
trap-family stability
active false-claim exposure
calibrated gated repair
calibrated repair robustness
PCMCI/DYNOTEARS graph-claim hook
pooled multivariate Transformer TSFM-adjacent baseline
frontier-diverse exposure/repair separation
edited-context rollout ablation
Moirai multivariate pretrained TSFM evidence via HF mirror
```

The manuscript skeleton and abstract/introduction draft are now available:

```text
analysis/manuscript_skeleton.md
analysis/abstract_introduction_draft.md
analysis/method_experiments_draft.md
analysis/boundary_case_decision.md
analysis/paper_draft_v0.md
aaai2027/paper.tex
aaai2027/paper.pdf
```

The AAAI-style initial draft has been converted and compiled. The next priority
is reviewer-facing polishing: page-limit compression, figure/table presentation,
checklist completion, and stronger external evidence.

---

## N1. Submission Polish Pass

Start now.

Acceptance criteria:

```text
Compress paper.tex toward the AAAI page budget without weakening the core story.
Complete ReproducibilityChecklist.tex using the current experiment artifacts.
Tighten figure captions and table captions so each states a reviewer-visible claim.
Audit every abstract/introduction claim against experiment_report.md and outputs/.
```

---

## N2. Stronger Evidence Before Heavy Writing

Run after N1 unless the writing pass reveals a missing control.

Acceptance criteria:

```text
DONE: Add at least one stronger multivariate TSFM or TSFM-adjacent baseline beyond the TCN prototype.
Add a semi-real or externally sourced time-series case only if intervention labels/ground truth are defensible.
DONE: Expand ACST repair reporting with confidence intervals or seed variability for the main rows.
Keep graph-recovery baselines framed as a separate evidence axis, not as direct intervention baselines.
```

---

## N3. Immediate Experiment Queue

Start here before returning to manuscript polish.

Acceptance criteria:

```text
DONE: Run at least one independent training-seed replicate of pooled_transformer_4090_20260701_server.
DONE: Create bootstrap or seed-block confidence intervals for pooled Transformer and gated repair main rows.
DONE: Update experiment_report.md with the stability readout.
Only add a semi-real case if the intervention/counterfactual ground truth is explicit enough to avoid overclaiming.
```

---

## N4. Leave-One-Trap-Out Generalization

Completed.

Acceptance criteria:

```text
DONE: Train pooled Transformer and intervention probes on four trap families.
DONE: Hold out the fifth trap family entirely for evaluation.
DONE: Run all five held-out traps on 4090.
DONE: Report whether gated repair generalizes or whether trap-specific intervention labels are required.
DONE: Treat failures as boundary conditions, not as negative results to hide.
```

---

## N5. Next Experiment Decision

External TSFM feasibility checked.

Candidate paths:

```text
DONE: External TSFM path. Chronos-small was evaluated from a local snapshot; Moirai R-small multivariate was evaluated through HF_ENDPOINT=https://hf-mirror.com. TimesFM/MOMENT remain optional extensions.
External data path: add a semi-real or public intervention dataset only if paired intervention/counterfactual labels are explicit.
Scaling path: increase FI-Bench dimensions or add unseen intervention amplitudes to test whether ACST/gated repair scales beyond four variables.
```

Preferred next gate:

```text
DONE: First check whether a clean external pretrained TSFM baseline is feasible on 4090.
DONE: If dependency friction is high, run the scaling path instead of losing time to environment work.
Next concrete experiment: add unseen intervention-amplitude stress tests for pooled Transformer + gated repair.
```

---

## N6. Intervention-Amplitude OOD Stress Test

Completed.

Acceptance criteria:

```text
DONE: Train/probe pooled Transformer on the current default intervention amplitudes.
DONE: Evaluate on lower and higher intervention amplitudes without retraining.
DONE: Report whether gated repair calibration survives amplitude shift.
DONE: Keep the result scoped as synthetic amplitude OOD, not real deployment robustness.
```

---

## N7. Remaining High-Value Experiment Options

Intervention-label efficiency under amplitude shift is completed.

```text
DONE: Multivariate external TSFM: Moirai/uni2ts dependencies, wrapper path, HF mirror loading, and formal 0:20 FI-Bench run are complete.
Higher-dimensional FI-Bench: expand from 4 variables to 8-12 variables and retest pooled Transformer/gated repair.
DONE: Intervention-label efficiency: run amplitude-aware active probe selection to see how many labels are needed to recover calibration under scale shift.
Semi-real intervention data: only proceed with explicit paired intervention outcomes.
```

Recommended next:

```text
Higher-dimensional FI-Bench. It directly tests whether the current story is a four-variable artifact.
```

---

## N8. Higher-Dimensional FI-Bench Stress Test

Completed.

Acceptance criteria:

```text
DONE: Add a dimension-augmented wrapper that appends distractor variables without changing the paired intervention ground truth.
DONE: Evaluate pooled Transformer direct and gated repair at dimensions 8 and 12.
DONE: Report whether forecast-intervention separation and repair behavior survive extra irrelevant/proxy variables.
DONE: Keep this framed as synthetic dimensional scaling, not real-world complexity.
```

---

## N9. Stop Criteria Before More Experiments

Completed for the current evidence set.

```text
DONE: Audited whether any current claim still lacks evidence.
DONE: Prioritized an external paired counterfactual-scenario case over more synthetic variants.
DONE: Added EpiCF single-policy as an ABM-calibrated external paired scenario, with explicit factual/counterfactual trajectories.
DONE: Scoped the result as paired scenario evidence, not real same-history do validation.
```

---

## N10. EpiCF External Replicate

Completed.

Acceptance criteria:

```text
DONE: Run an independent EpiCF split/training-seed replicate with SEED=1.
DONE: Pull results, generate county-block CIs, and compare against the first EpiCF run.
DONE: The qualitative pattern repeats, so C12 is replicated external paired-scenario evidence.
DONE: Keep the C12 scope limited to ABM-calibrated paired scenarios, not real same-history do.
```

---

## N11. EpiCF Probe-Label Efficiency

Completed.

Acceptance criteria:

```text
DONE: Measure how many labeled EpiCF probe counties are needed to reduce counterfactual scenario false claims.
DONE: Compare random county selection with an active selection rule based on direct counterfactual gap.
DONE: Report budget curves for ridge and gated probes on held-out test counties.
DONE: Do not overclaim this as ACST superiority; active_direct_claim is worse than random at low budgets.
```

---

## N12. EpiCF Active Selector Refinement

Completed for seed0.

Acceptance criteria:

```text
DONE: Add feature-diverse and claim+diverse active county selection rules using unlabeled model features.
DONE: Rerun the EpiCF probe-budget curve with random, direct-claim, feature-diverse, and claim+diverse selectors.
DONE: Feature diversity fixes the low-budget active failure on seed0.
DONE: Keep the conclusion selector-sensitive until replicated on an independent split.
```

---

## N13. EpiCF Active Selector Replicate

Completed.

Acceptance criteria:

```text
DONE: Run the selector-refined EpiCF probe-budget experiment with SEED=1.
DONE: Pull results and generate county-block CIs.
DONE: Downgrade C14 because the low-budget feature-diverse advantage is split-specific.
DONE: Record the robust conclusion as external active-selector sensitivity, not feature-diverse superiority.
```

---

## N14. Experiment Freeze Check

Completed.

```text
DONE: The current experiment set covers synthetic P0, TSFM-adjacent baselines, mechanism-OOD, amplitude-OOD, label efficiency, dimensional scaling, and an external paired counterfactual-scenario case.
DONE: Do not add more synthetic variants unless they change the paper's upper-bound claim.
DONE: Do not add more EpiCF selector seeds unless the paper needs a variance table for active selection.
DONE: Complete evidence-compression pass in aaai2027/paper.tex and compile paper.pdf.
DONE: Complete ReproducibilityChecklist.tex conservatively.
```

---

## N15. Paper Polish Pass

Completed.

```text
DONE: Redrew the paper-facing figures from CSV assets with a publication layout.
DONE: Reworked paper.tex around separate evidence axes, active exposure, calibrated repair, and boundary conditions.
DONE: Added a reviewer-facing evidence map so strong results and non-claims are explicit.
DONE: Compiled aaai2027/paper.pdf to 8 pages, with seven pages of body material and page 8 starting with References.
DONE: Rendered the updated PDF pages and visually checked Figures 1-3, the evidence map, and the References page.
```

---

## N16. Next Experiment Push

Start next.

```text
Decide whether the next run should strengthen external evidence or add a targeted failure probe.
Preferred option: one additional external paired-scenario robustness run only if it changes the selector-sensitivity conclusion.
Alternative option: a targeted regime-switch repair experiment to test whether the current LOTO failure can be turned into a calibration diagnostic.
Update experiment_report.md only after a new run finishes and is pulled locally.
```

---

## N17. Claim-Audit Follow-Ups

In progress.

```text
DONE: Run ACST acquisition sensitivity: vary the denominator constant around 0.05 and the diversity/risk weighting used by ACST-diverse.
DONE: Update experiment_report.md with the exposure-vs-repair sensitivity readout and add the result to the paper-facing evidence ledger.
DONE: Stage and run the Moirai multivariate TSFM code path through HF_ENDPOINT=https://hf-mirror.com.
Evaluate CausalTimePrior / Large Causal Models only if their released code and data can be run under a fair paired-do protocol; otherwise keep them as related-work positioning.
Add a real observed-intervention dataset only if it contains defensible paired intervention outcomes; do not replace FI-Bench ground truth with weak observational proxies.
Prepare a compact supplement or appendix with hyperparameters, seed ranges, model sizes, probe budgets, and exact selection rules if the venue allows it.
```

---

## N18. Regime-Switch Repair Diagnostic

Completed.

```text
DONE: Turn the leave-one-trap-out regime_switch failure into a concrete calibration diagnostic.
DONE: Compare in-family, leave-one-trap-out, and small labeled regime_switch budgets.
DONE: Report that 20/40/80 random regime labels reduce gated false claims to 0.100/0.050/0.011, while in-family full coverage reaches 0.000.
DONE: Break down failures into missed-large-effect, magnitude-failure, and ok categories.
DONE: Update experiment_report.md and the paper-facing evidence ledger.
```

---

## N19. Regime-Switch Diagnostic Replicate

Completed.

```text
DONE: Run the same regime_switch diagnostic with training seed 1.
DONE: Keep the same data split first, so the only changed variable is model initialization/training stochasticity.
DONE: The qualitative recovery curve repeats: no-regime-label false claims remain 1.000; random 20/40/80 labels reduce gated false claims to 0.089/0.022/0.006; in-family full remains 0.000.
DONE: Update experiment_report.md with a two-seed summary and add the replicate summary CSV.
```

---

## N20. Regime-Switch Data-Split Replicate

Completed.

```text
DONE: Run the regime_switch diagnostic with a shifted train/probe/test seed split, not just a different training seed.
DONE: Used train/probe/regime-pool seeds 20:180 and test seeds 220:280, with training seed 0.
DONE: The qualitative recovery curve repeats: no-regime labels fail at false=1.000, random 20/40/80 labels recover to 0.083/0.039/0.028, and in-family full reaches 0.000.
DONE: Update experiment_report.md with the three-run summary.
```

---

## N21. Evidence Integration Gate

Completed.

```text
DONE: Update paper.tex and paper-facing tables to consume C15 and C16.
DONE: Add the regime-switch diagnostic to the main text as a compact boundary table.
DONE: Keep the paper within the 8-page PDF with page 8 beginning at References.
DONE: Decide not to launch another synthetic experiment family immediately.
```

---

## N22. Final Reviewer-Style Paper Pass

Completed.

```text
DONE: Read the compiled PDF as a strict reviewer, not as the author.
DONE: Check whether every abstract/introduction/conclusion claim is explicitly supported by a table, figure, or cited experiment report row.
DONE: Check that figure/table captions are not stale after adding the regime-switch diagnostic.
DONE: Verify page budget again after edits: page 8 still begins with References.
DONE: Record the claim-evidence audit in analysis/n22_reviewer_pass_20260709.md.
DONE: Decide not to launch another experiment immediately.
```

---

## N23. Reviewer-Driven Novelty and Scope Hardening

Completed.

```text
DONE: Used analysis/review_upgrade_20260709.md as the controlling review brief.
DONE: Reframed the paper as an intervention-claim audit/stress-test benchmark, not a new causal estimator.
DONE: Changed the title scope from time-series foundation models to time-series forecasting models while retaining foundation-model motivation.
DONE: Added a compact formal scaffold and non-identification claim.
DONE: Added ACST-diverse implementation details and gated-repair gate/features/calibration details.
DONE: Added related-work bridge to Granger, DiD, synthetic control, counterfactual forecasting, and active causal design/discovery.
DONE: Ran gate/false-threshold diagnostic C17 on 4090 and integrated the result into experiment_report.md and paper.tex.
DONE: Recorded the resolution matrix in analysis/n23_reviewer_novelty_resolution_20260709.md.
DONE: Kept the 8-page PDF constraint: page 8 begins with References.
```

---

## N24. Final Visual QA and Reproducibility Alignment

Completed.

```text
DONE: Rendered the compiled PDF and inspected page 7 and page 8.
DONE: Verified paper.pdf has 8 pages and page 8 begins with References.
DONE: Updated ReproducibilityChecklist.tex for the formal scaffold and gate/false-threshold diagnostics.
DONE: Compiled ReproducibilityChecklist.pdf successfully.
DONE: Added C17 and all paper-facing diagnostic assets to experiment_report.md.
DONE: No immediate required experiment remained for the C17 paper state.
Superseded by N25: the upper-bound push added ACST-frontier, rollout ablation, and a completed Moirai multivariate TSFM run.
```

---

## N25. Upper-Bound Experiment Push

Completed.

```text
DONE: Implemented ACST-frontier selection with representation-shift/diversity terms.
DONE: Smoke-tested ACST-frontier locally and ran the full 4090 budget curve.
DONE: Pulled ACST-frontier JSON/MD/CSV/PNG assets and added C18 to experiment_report.md.
DONE: Implemented edited-context rollout ablation with no_edit, final_edit, and persistent_edit variants.
DONE: Smoke-tested rollout ablation locally and ran the full 4090 experiment.
DONE: Pulled rollout-ablation JSON/MD/CSV assets and added C19 to experiment_report.md.
DONE: Implemented MoiraiMultivariateForecaster, --include-moirai / --skip-chronos flags, and scripts/run_tsfm_moirai_4090.sh.
DONE: Verified server dependencies: uni2ts, gluonts, lightning are installed.
DONE: Loaded Salesforce/moirai-1.0-R-small through HF_ENDPOINT=https://hf-mirror.com and ran the formal 0:40 FI-Bench parity experiment.
DONE: Pulled Moirai JSON/MD/scatter assets, generated by-model/by-trap CSVs, and upgraded C20 to the 40-seed result in experiment_report.md.
DONE: Integrated C18/C19 into paper.tex without breaking the 8-page constraint.
DONE: Recompiled paper.pdf and ReproducibilityChecklist.pdf, rendered pages 6-8, and recorded the claim audit in analysis/n25_upper_bound_push_20260709.md.
```

---

## N26. Experiment Narrative and Figure/Table Presentation

Completed.

```text
DONE: Rebuilt the Experiments section as a reviewer-facing RQ1-RQ5 proof chain.
DONE: Added an explicit reading order: forecast/intervention separation, model/interface robustness, active exposure, label repair, repair boundaries, and external graph evidence.
DONE: Converted the core results table into a full-width table with both average metrics and regime-switch hard-trap columns.
DONE: Tightened Figure 2 and Figure 3 captions so exposure, repair, and boundary claims are visually separable.
DONE: Recompiled paper.pdf to 8 pages and verified page 8 begins with References.
DONE: Rendered pages 5-8 and visually checked table placement, figure readability, and reference-page alignment.
DONE: Recorded the presentation audit in analysis/n26_experiment_narrative_20260709.md.
```

---

## N27. Upper-Ceiling Method Upgrade

Start now.

The paper must not settle as a benchmark-only paper. The next identity is:

```text
Budgeted intervention-claim discovery for time-series forecasting interfaces.
```

The benchmark is evidence infrastructure; the main contribution should become a
principled problem definition plus an active method for finding unsupported
intervention claims under a limited intervention-label budget.

Acceptance criteria:

```text
Define the method-level problem: choose B probes that maximize discovered false
intervention claims, not generic forecast error or graph recovery.
DONE: Implement a principled acquisition suite beyond the original ACST ratio:
effect-only, forecast-confidence/product-risk, BICD, BICD-diverse,
BICD-adaptive, and an oracle false-claim upper bound.
DONE: Run a full 4090 gated-repair/exposure experiment with the new suite.
DONE: Report both exposure and downstream repair because the strongest high-ceiling
claim is the counterintuitive exposure/repair tension.
DONE: Upgrade theory_proofs.md with the budgeted discovery objective and supported
surrogate assumptions.
DONE: Record the external intervention case scan in analysis/n27_external_case_scan_20260709.md.
DONE: Add C21 to experiment_report.md.
DONE: Rewrite the paper identity around method + empirical law rather than benchmark.
Search for one hard external intervention case only if it has defensible
paired or quasi-experimental intervention outcomes.
```

High-ceiling target claim:

```text
The probes that are optimal for discovering false intervention claims are not
necessarily optimal for repairing the model. This makes intervention auditing a
distinct active-learning problem, not just a benchmark or a causal-discovery
variant.
```

Current N27 decision:

```text
The separation is strong enough to rewrite the paper identity. Exposure-optimal
selectors approach the oracle false-claim upper bound but can be actively bad
for repair; BICD-diverse and BICD-adaptive recover repair at budget 40 while
keeping high exposure. The paper now contains the method-level objective and an
updated Figure 2. Next step: run a final reviewer pass against the new identity
and decide whether a scoped real-policy quasi-experiment is worth the page cost.
```

---

## Claims Not Allowed Yet

Do not claim:

```text
TSFMs generally fail at causality.
ACST is better than all temporal causal discovery methods.
FI-Bench is more realistic than CausalTime or CausalTimePrior.
Forecast-intervention gap holds in real-world deployments.
Active probes certify real causal effects without assumptions.
```

Allowed current claim:

```text
Synthetic FI-Bench P0 shows that forecast error, do-trajectory error, and
treatment-effect false claims can separate sharply. Active probes expose false
do-claims faster than random, and calibrated gated probes reduce false claims in
the synthetic P0 setting across a horizon/noise sweep. Pooled Transformer,
Chronos-small, Moirai R-small multivariate, leave-one-trap-out, amplitude
shift, label-efficiency, and dimension-augmented runs define the current
boundary conditions. EpiCF adds
ABM-calibrated paired counterfactual-scenario evidence, but not real
same-history do validation. External active selection is selector- and
split-sensitive. The held-out regime_switch failure is now identified across
two training seeds and a shifted data split as a missed-large-effect calibration
boundary that can be reduced with mechanism-specific labels. ACST-frontier
strengthens exposure while reinforcing that exposure and repair are different
objectives. Rollout ablations show that the gap is not specific to one hard
final-value edit.
```
