# N58 Medium-Budget Honest-Affine Retrospective Preregistration

Date frozen: 2026-07-13  
Status: viewed-N53 falsification only  
Fresh responses authorized: no  
Old N54 reserve: sealed

## Why This Is a New Scope

N57 fixed budgets 10/20/40/80 and failed before outcome evaluation because 7/19
B10 cells had no 80%-efficient anchor with adaptive slack. N58 does not rewrite
that result. It declares a medium-budget applicability domain, using
20/40/60/80 because N57's failure was query-time design feasibility rather than
an observed correction metric.

## Frozen Model and Design

```text
target: scalar true mean intervention effect
feature: four target-group indicators + standardized predicted mean effect
dimension: 5
correction: Ridge(alpha=1.0, fit_intercept=False)
ridge lambda in G-risk: 1.0
full static design: exact determinant-optimal shared-affine design
anchor efficiency: eta=0.8 relative to the full-budget design's max leverage
anchor size: smallest feasible m in [5,B-1]
reference: unlabeled pool + test query-time predicted effects and groups
```

The exact design and budget-threshold proofs are frozen in
`analysis/n57_shared_affine_theory_20260713.md`.

## Frozen Search

Query the complete anchor first. Then fill `B-|A_B|` slots with full-candidate
ENS using 25 neighbors and Beta prior 1.0. A candidate is admissible exactly
when group lower/upper bounds can still be completed in the remaining slots.
There is no approximate solver state.

The primary correction reader uses anchor labels only. A separate
`all_selected` readout is declared selection-biased and cannot rescue the
primary gate.

## Data Matrix

```text
ResComp: 14 available finite N53 cells
VAR: 5 sensitivity cells
budgets: 20,40,60,80
pool/test: 100/100 per cell
old N54 response burns: never generated or opened
```

All N53 outcomes are viewed; this replay can reject N58 but cannot establish a
paper-facing success.

## Methods

```text
honest_affine_ens
static_affine_d
ens
group_kcenter
failure_mass_herding
```

For B20/B40 only, immutable N53 CP-ENS and N55 partition CP-ENS selections are
additional historical comparisons. No B60/B80 extension is fabricated.

Every baseline correction uses the same shared-affine feature map and all labels
selected by that baseline. This favors baselines relative to the primary honest
reader and avoids changing the learner across selection methods.

## Integrity Checks

```text
anchor and static design use no pool/test response;
flipping every never-queried label leaves the candidate order unchanged;
every prefix retains exact terminal group completion;
all terminal sets have size B with no duplicates and satisfy group bounds;
all correction predictions are finite;
all anchor-only predictions are invariant to non-anchor outcome changes;
no old N54 file is accessed.
```

## Inference

Paired contrasts use 10,000 hierarchical bootstrap draws. Four-system bundles
are outer units; available reader seeds are resampled within a selected bundle.
Report pointwise 95% percentile intervals and a four-budget max-deviation
simultaneous interval.

## Decision Gate

For each reader, all must hold:

```text
infrastructure pass;
candidate discovery minus static design > 0 at every budget;
at least two pointwise discovery lower endpoints > 0;
candidate discovery / ENS discovery >= 0.8 at every budget;
candidate minus static pooled false risk <= 0.02 at every budget;
candidate minus static worst-group false risk <= 0.02 at every budget;
candidate minus static effect MAE <= 0 at every budget;
no observed Pareto domination by herding or another available baseline.
```

Both ResComp and VAR must pass for retrospective viability. Any failure freezes
N58 as `PIVOT`; no threshold, efficiency, budget, or reader sweep follows.
