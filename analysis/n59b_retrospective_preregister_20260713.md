# N59B DIWS Retrospective Preregistration

Date frozen: 2026-07-13  
Status: viewed-N53 falsification only  
Fresh responses authorized: no  
Old N54 reserve: sealed

## Hypothesis

N59A showed that unrestricted N58 replacements help ResComp discovery but hurt
VAR discovery, while W-decorrelation does not solve correction. DIWS tests
whether a complete information-certified witness can keep only replacements
supported by both the frozen development belief and the queried-history belief.

## Frozen Data and Model

```text
ResComp: 14 available N53 cells
VAR: 5 sensitivity cells
budgets: 20,40,60,80
correction feature: four group indicators + standardized predicted effect
primary reader: Ridge(alpha=1, fit_intercept=False) on all selected outcomes
search posterior: Beta-smoothed 25-NN, prior=1
query order: full-candidate ENS restricted to the current witness
```

## Frozen DIWS Certificate

The initial witness is the exact size-B shared-affine D-design. At most one
same-group exchange is attempted before each query. It must be coordinatewise
non-worse under the development-only and queried-history failure probabilities,
with at least one strict gain, and retain:

```text
standard root D-efficiency >= 0.8;
ridge G-risk ratio on the pool+test query-time reference <= 1.25;
the original group-count vector;
the complete queried prefix.
```

Ties use the frozen lexicographic rule in
`analysis/n59b_diws_theory_20260713.md`. No response outside the queried prefix
may affect a score, exchange, or order.

## Methods and Ablations

```text
diws
diws_frozen_only
diws_current_only
static_affine_d
ens
group_kcenter
failure_mass_herding
n58_honest_affine_ens (immutable historical order)
```

All methods use the same all-selected shared-affine Ridge correction. DIWS and
static design additionally report W-decorrelated Ridge with lambda 1 as a
diagnostic. W results cannot rescue the primary.

ENS, group-k-center, herding, and N58 candidate orders are byte-for-byte
inherited from N58 together with their server-side hidden-label checks. They are
not numerically regenerated under a different BLAS environment. Hidden-label
replay in N59B is required for all three newly computed DIWS variants.

## Infrastructure Gate

Require exactly 19 cells and all four budgets, with zero:

```text
selection-size or duplicate violations;
hidden-label invariance violations;
queried-prefix outside witness violations;
terminal witness mismatch;
group-count changes relative to static design;
D-efficiency or G-risk certificate violations;
accepted-exchange recomputation mismatches;
nonfinite predictions or metrics;
old N54 access.
```

## Statistical Gate

Use 10,000 paired hierarchical bootstrap draws. Four-system bundles are outer
units and available reader seeds are inner units. Report pointwise percentile
intervals and four-budget max-deviation simultaneous intervals.

For each reader, all conditions must hold:

```text
DIWS minus static mean discoveries > 0 at every budget;
at least two pointwise discovery lower endpoints > 0;
DIWS / ENS discoveries >= 0.8 at every budget;
DIWS minus static pooled false risk <= +0.02 at every budget;
DIWS minus static worst-group false risk <= +0.02 at every budget;
DIWS minus static effect MAE <= 0 at every budget;
no observed Pareto domination by any declared method or ablation.
```

Both readers must pass. Otherwise the result is `PIVOT_NO_FRESH_DATA`; no
threshold, readout, budget, exchange-count, or dominance-mode sweep follows.

## Confirmation Boundary

Even a retrospective pass is only a viability result. DIWS and the shared-affine
representation were chosen using viewed N53 evidence, and ResComp remains 14/15.
Confirmation requires newly generated dynamic-system families absent from all
N56--N59 decisions. The old N54 reserve remains permanently unauthorized.
