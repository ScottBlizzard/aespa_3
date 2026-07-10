# Upgraded Meta-Review and Novelty Diagnosis

Date: 2026-07-09

Paper under review: `A Forecast Is Not an Intervention: Active Causal Stress-Testing of Time-Series Foundation Models`

This file upgrades the two external-style reviews in this folder into a single stricter reviewer-facing diagnosis. It treats the manuscript as an AAAI submission, not as an internal project note.

## Bottom-Line Verdict

Current paper quality after the latest evidence integration:

- If framed as a **benchmark/audit paper for intervention claims in forecasting models**: borderline weak accept / high-risk accept.
- If framed as a **new causal method or a strong time-series foundation-model paper**: borderline reject.
- Most likely current score band: **5.5-6.0 / 10**.
- Main acceptance path: make the novelty precise, reduce TSFM overclaiming, formalize the forecast-intervention gap, and make the active/gated parts look principled rather than ad hoc.

The paper is not weak because the idea is uninteresting. It is weak where it still asks reviewers to infer too much:

1. Why this is a new scientific object rather than a known causal warning repackaged for forecasting.
2. Why the benchmark/stress-test design is enough to support the title-level claim.
3. Why ACST and gated repair are more than simple heuristics.
4. Why the "foundation model" wording is deserved when the strongest multivariate result is still a pooled Transformer trained in-house and Chronos is only used through a limited univariate wrapper.

## Novelty Diagnosis

The user's concern is correct: **novelty is currently the most fragile part of the paper**.

The current manuscript should not sell itself as:

- a fundamentally new causal inference algorithm;
- a general theory of when forecasting models fail under intervention;
- a complete evaluation of time-series foundation models;
- a real-world intervention benchmark.

Those claims are too large for the evidence.

The manuscript's real novelty is narrower but still publishable if stated sharply:

1. **Claim-type separation for forecasting models.** The paper separates forecast accuracy, graph recovery, intervention trajectory error, treatment-effect error, exposure-conditioned claims, and repairability. This is a useful audit grammar, not just another forecasting metric.
2. **Paired mechanism traps for forecast-intervention failures.** FI-Bench creates settings where ordinary predictive validation can look good while do-trajectory or effect claims fail. The important object is the paired observational/interventional stress test.
3. **Active causal stress-testing as auditing, not discovery.** ACST is novel only if framed as an efficient way to find false intervention claims under a fixed query budget, not as active causal discovery.
4. **Boundary dashboard for repairability.** The gated and regime-switch results show that some failures are calibration/label-efficiency problems while others expose mechanism extrapolation boundaries.

The weak novelty points are:

1. "Forecast is not intervention" is conceptually known from causal inference.
2. The ACST acquisition score is simple and may look hand-designed.
3. Gated repair is currently a practical fix, not a novel model class.
4. Synthetic-only evidence makes the benchmark contribution easier to dismiss.
5. "Foundation model" language is under-supported unless stronger pretrained TSFM evidence is added.

Recommended novelty framing:

> We do not claim a new causal estimator. We introduce a stress-testing protocol for intervention claims made by time-series forecasting models, define false-do-claim metrics that deliberately decouple predictive accuracy from intervention validity, and show that active probe selection and limited interventional calibration expose which failures are detectable, repairable, or still out-of-family.

This framing is less glamorous than "new causal method", but it is more defensible and reviewer-proof.

## Upgraded Reviewer 1: Strict Methodology Reviewer

Recommendation: Reject unless revised.

Score: 5 / 10.

Major concerns:

1. **The paper needs a formal core.** The central distinction between observational forecasting and intervention rollout is intuitively right, but the manuscript still lacks a compact formal statement. At minimum it needs a definition of the edited-context intervention query and one proposition showing that low observational forecast error does not identify an interventional response without assumptions tying the observational conditional to the post-intervention structural mechanism.
2. **The title overreaches.** "Time-Series Foundation Models" creates an expectation of broad pretrained TSFM evaluation. The evidence includes a pooled Transformer and a limited Chronos-small wrapper. This is useful but does not justify a broad TSFM claim.
3. **ACST looks like a heuristic.** The score `|effect| / (forecast error + constant)` is intuitive, but the paper does not yet explain why this acquisition objective is the right one, how sensitive it is to the constant, or how it compares with simpler alternatives.
4. **Gated repair is underspecified.** The paper reports strong false-claim reduction, but the reader needs classifier features, training protocol, calibration details, and failure analysis. Zero false-claim rates will otherwise look suspicious.
5. **Synthetic scope must be stated as a design choice.** FI-Bench is acceptable as a diagnostic benchmark, but only if the paper explicitly says it is not validating real-world do-effects.

Required revisions:

- Add a short formal subsection with definitions and one proposition.
- Change the contribution wording from "TSFM causality" to "stress-testing intervention claims in forecasting models".
- Add a methods paragraph for ACST-diverse, acquisition sensitivity, and budget protocol.
- Add a compact gated-repair details paragraph or table.
- Add a limitation sentence every time EpiCF or FI-Bench might be mistaken for real intervention validation.

## Upgraded Reviewer 2: Sympathetic Benchmark Reviewer

Recommendation: Weak accept if tightened.

Score: 6 / 10.

Strengths:

1. The paper targets a real failure mode: predictive models are increasingly used to narrate intervention effects.
2. The evidence map is unusually honest. It distinguishes supported claims from non-claims.
3. FI-Bench is useful because it evaluates failure modes that standard forecast benchmarks hide.
4. The graph-vs-do distinction is valuable. A method can recover graph structure yet still be poor for trajectory/effect claims.
5. The regime-switch diagnostic is strong because it shows a boundary condition rather than hiding a failure.

Concerns:

1. The novelty would be stronger if the manuscript explicitly called itself a **claim-audit benchmark**, not a causal modeling breakthrough.
2. The paper needs one or two stronger visual summaries. A reviewer should be able to understand the full story from the first figure and the main result table.
3. The repair results need clearer wording: they show that limited labels can repair many synthetic stress-test failures, not that the model has learned general intervention causality.
4. The paper should add at least a small "what would falsify this benchmark" paragraph: e.g., if a strong pretrained model had both low forecast error and low do-error across FI-Bench, the benchmark would become a useful positive certificate.

Required revisions:

- Put the audit framing in the abstract and final introduction paragraph.
- Make Figure 1/overview visually encode the six evidence axes.
- Move the strongest cautionary boundary case near the main results, not only in limitations.
- Make the claims-not-allowed language visible in the paper's prose.

## Upgraded Reviewer 3: Novelty-Focused Reviewer

Recommendation: Borderline reject until the contribution is sharpened.

Score: 5 / 10.

Novelty assessment:

The broad idea that forecasting is not causal intervention is not new. Causal inference, Granger causality debates, synthetic control, and counterfactual forecasting all touch nearby territory. The manuscript becomes novel only when it operationalizes that warning as a reusable stress-test protocol for time-series forecasting models.

What is new enough:

- false-do-claim metrics tied to edited-context intervention rollouts;
- paired observational/interventional mechanism traps for forecast models;
- active selection of high-risk intervention claims under query budget;
- a repairability/boundary analysis separating label-efficient calibration from out-of-family mechanism failure.

What is not yet new enough:

- the simple ACST score alone;
- the gated repair model alone;
- the statement that observational predictive accuracy does not imply causal validity;
- evaluation on synthetic DGPs without stronger benchmark positioning.

Required revision:

The introduction must answer this exact question:

> What would a reviewer learn from this paper that they would not already know from standard causal inference?

Suggested answer:

> They learn how to audit intervention-style claims made by time-series forecasting models even when those models are not causal estimators, using paired stress-test mechanisms, false-do-claim rates, active probe selection, and repairability diagnostics.

## Meta-Review

The reviewers agree on the value of the problem and the clarity of the current evidence map. They disagree on acceptance because the paper currently sits between three identities:

1. a causal inference methods paper;
2. a time-series foundation model evaluation paper;
3. a benchmark/audit paper.

It is weakest as (1), under-supported as (2), and strongest as (3).

Therefore the revision should choose identity (3) and make every section serve it.

Meta-review decision: **major revision needed before submission**.

Main required changes:

1. **Reframe novelty.** Say the contribution is a stress-testing/audit protocol for intervention claims, not a new causal estimator.
2. **Reduce title-level overclaim.** Consider replacing "Time-Series Foundation Models" with "Time-Series Forecasting Models" unless additional pretrained TSFM experiments are added.
3. **Add formal scaffold.** Include definitions for observational forecast query, edited-context intervention query, false-do-claim, and a proposition about non-identification without structural assumptions.
4. **Make ACST principled.** Add acquisition-score rationale, sensitivity, and a simple baseline comparison explanation.
5. **Make gated repair transparent.** Add classifier/features/training/calibration details and explain why zero false-claim results are bounded to synthetic P0.
6. **Strengthen related work.** Add short coverage of synthetic control/DiD, Granger vs intervention, counterfactual forecasting, and active causal discovery/design.
7. **Keep the boundary case visible.** The regime-switch failure should be used as evidence of intellectual honesty and diagnostic value.

## Priority Action Plan

P0: Must do before the next serious PDF review.

- Add a `Novelty and Scope` paragraph in the introduction that explicitly frames the paper as an audit/stress-test benchmark.
- Add one formal definition/proposition block in the method section.
- Tighten title/abstract wording to avoid overclaiming TSFMs unless more pretrained TSFM evidence is added.
- Add gated repair implementation details: gate model, features, label source, training split, thresholding/calibration, and failure modes.
- Add ACST-diverse details: candidate pool, score, diversity constraint, constant sensitivity, random baseline relation.
- Add a short related-work paragraph covering DiD/synthetic control/Granger/active causal discovery as neighboring but different.

P1: Best next experiments if compute time is available.

- Evaluate at least one real pretrained multivariate TSFM or openly available pretrained forecasting model if installation is feasible.
- Add false-claim threshold sensitivity or ROC/AUC analysis to reduce dependence on one threshold.
- Add edited-context rollout ablation: hard edit vs soft edit, one-step vs multi-step rollout.
- Add gate diagnostics: confusion matrix, ROC/PR, accepted/rejected effect-size distribution, and failure examples.
- Add ACST baseline comparison: random, effect-size only, forecast-error only, and the current ratio score.

P2: Nice-to-have.

- Add computational cost and query-budget scaling.
- Add a small "negative result" panel for EpiCF selector instability.
- Add appendix-level generator and split details if page budget allows or if supplementary material is available.

## Novelty Decision

The novelty is **not enough** if we keep the current paper identity as a broad TSFM causal-method paper.

The novelty is **probably enough for AAAI** if we make it a rigorous audit/benchmark paper and defend that identity consistently.

The highest-return revision is not another small table. It is:

1. sharpen the contribution claim;
2. add a small formal core;
3. make ACST/gated repair transparent;
4. reduce foundation-model overclaim;
5. optionally add one strong pretrained-model experiment if feasible.

This should be the next work item before final visual QA.
