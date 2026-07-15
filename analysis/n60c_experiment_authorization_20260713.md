# N60D Reuse-Price Feasibility Authorization

Date frozen: 2026-07-13  
Status: viewed N53 caches only  
Fresh responses: not authorized  
Old N54 reserve: sealed

## Question

Can one finite, development-only correction class support an exact decomposition
of the observed discovery shortfall into:

```text
intrinsic price of satisfying a reader-support condition;
failure-score estimation regret inside the same feasible family?
```

This is a feasibility test for the N60C thesis, not a method result.

## Immutable Inputs

Use all 14 ResComp and 5 VAR N53 cache cells, with budgets
`B={20,40,60,80}`. Cache hashes must be written to the output manifest. Test
responses are evaluation-only. Pool labels may enter only the explicitly named
oracle optimizations and post-selection metrics.

## Frozen Correction Function Class

For each cell, form the query-time feature vector from standardized 20-D
coverage features, predicted mean effect, and four generator indicators. Train
exactly ten scalar-effect hypotheses on the 100 development outcomes:

```text
Ridge(alpha=10): full development plus four leave-one-generator-out fits;
ExtraTrees(128 trees, min_samples_leaf=2, max_features=1.0, seed=0):
    full development plus four leave-one-generator-out fits.
```

Evaluate these hypotheses on the candidate pool and the unlabeled pool-plus-test
reference covariates. The finite difference class contains every nonzero pair
of hypotheses. Normalize each difference to reference mean square one. Use the
fixed base functional `nu0(h)=0.05`.

No pool/test response may train or select this function class.

## Reader-Relative Support

For a size-B selected pool set `S`, compute

```text
V_F(S) = max_{h in F-F, x in reference}
         h(x)^2 / [0.05 + B^{-1} sum_{i in S} h(x_i)^2].
```

All selections obey the same proportional four-generator quota bounds used by
N59B. Let `V*_B` be the minimum feasible condition number. Primary reuse
sufficiency is `V_F(S) <= 1.25 V*_B`; `1.0` and `2.0` are descriptive frontier
anchors only and cannot replace the primary decision.

For fixed `v`, encode every condition as a linear inequality in binary set
indicators. Use HiGHS mixed-integer optimization with relative MIP gap at most
`1e-6`; bracket `V*_B` to relative width at most `1e-4`. Independently recompute
every returned set's unscaled condition number and quota counts.

## Frozen Failure Score

The only usable score is the N60A context expert: Beta-smoothed 25-NN failure
probability fitted on all development labels with prior 1. No k, prior,
representation, calibration, or score-family change is permitted.

## Five Sets Per Cell and Budget

```text
F-optimal:
    maximize context score within 1.0001 * V*_B;

oracle-unconstrained:
    maximize true pool failures under size and group quotas only;

oracle-reuse:
    maximize true pool failures under V_F(S) <= 1.25 V*_B;

estimated-unconstrained:
    maximize context score under size and group quotas only;

estimated-reuse:
    maximize context score under V_F(S) <= 1.25 V*_B.
```

The two oracle sets are diagnostic upper bounds. They are prohibited as method
results.

## Readouts

For every set report:

```text
selected true failures and context-score sum;
V_F(S), relative V_F/V*_B, quotas, solver status, and MIP gap;
selected-label-only scalar ExtraTrees correction on held-out test effects;
pooled and worst-generator false-claim risk;
mean absolute effect error and shifted trajectory RMSE.
```

The realized correction reader is the frozen 128-tree, leaf-2 scalar-effect
reader already used in the N53 attainability diagnosis.

Define

```text
intrinsic_price = failures(oracle-unconstrained) - failures(oracle-reuse)
score_regret    = failures(oracle-reuse) - failures(estimated-reuse).
```

Both are nonnegative by independently verified oracle optimality. Negative
values invalidate the run.

## Decision Gates

Collapse model seeds inside each outer unit before reader-level decisions.

### A. Reader-support validity

Across the five frozen sets, pairwise ordering by `V_F` must agree with ordering
by held-out effect MAE in at least 60% of comparable within-cell-budget pairs in
each reader. A pair is comparable only when neither `V_F` nor MAE is tied within
`1e-10`; tied pairs are omitted rather than counted favorably. In addition,
F-optimal mean MAE must be no worse than
oracle-unconstrained mean MAE at at least three of four budgets in each reader.

### B. Useful certified family

`oracle-reuse` must retain at least 80% of `oracle-unconstrained` discoveries at
all four budgets in both readers. This asks whether reusable high-discovery sets
exist, not whether the learned score can find them.

### C. Score attainability

`estimated-reuse` must retain at least 90% of `oracle-reuse` discoveries at all
four budgets in both readers. This isolates score estimation from intrinsic
reuse cost.

### D. Infrastructure

All 76 budget cells must have optimal/within-gap solver status, exact size and
quota compliance, independently recomputed F-condition compliance, finite
metrics, zero hidden-label use in non-oracle sets, and a complete hash manifest.

## Branching Rule

```text
A+B+C+D pass:
    authorize a separately preregistered prospective algorithm;

A+B+D pass but C fails:
    retain the price decomposition and abstention thesis, but do not claim a
    usable acquisition method or run fresh responses;

A or B or D fails:
    reject the N60C method identity and return to the scoped negative paper.
```

No threshold, model class, base functional, or score is revised after outputs
are viewed.
