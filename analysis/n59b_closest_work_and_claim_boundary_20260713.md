# N59B Closest-Work and Claim Boundary

Date frozen: 2026-07-13

## Direct Collisions

| Work | Already owns | N59B may not claim | Remaining distinction |
|---|---|---|---|
| Jiang et al., ICML 2017 | budget-aware efficient nonmyopic active search | nonmyopic rare-target search | ENS is the query-order baseline inside a certified terminal witness |
| Malkomes et al., ICML 2021 | constrained active search and diverse satisfactory-region coverage | multiobjective or constrained active search | the constraint is a terminal correction information matrix for the same queried outcomes |
| Fontaine et al., ICML 2021 | online A-optimal active linear regression | adaptive optimal design | N59B uses borrowed D/G criteria and proves only witness invariants |
| Wang et al., NeurIPS 2021 | contextual test prioritization from prior tested correctness | contextual failure scoring | N59B's k-NN failure scores are inherited baselines |
| Yu et al., NeurIPS 2023 | integrated active testing, learning, feedback, and unbiased risk estimation | first shared testing--learning label budget | N59B counts paired intervention failures and trains a held-out effect-correction reader |
| Deshpande et al., 2020 | W-decorrelation for adaptive linear models | adaptive regression debiasing | W is an ablation after N59A; the primary controls selected-set composition |
| N53/N55 in this project | exact prefix completion for radius and partition support | prefix completion in general | N59B's witness certifies the declared shared-affine information geometry |
| N58 in this project | honest precision-relative anchor plus ENS | honest sample splitting | N59B uses every selected outcome and controls terminal composition instead |

## Candidate Object

N59B studies one narrow object:

```text
Under one budget of paired intervention outcomes, maintain a complete size-B
terminal witness for the declared shared-affine correction model. Before each
query, permit at most one same-group witness exchange only if the incoming point
is non-worse under both the frozen development failure belief and the current
queried-history belief, while exact D-efficiency and reference G-risk checks
continue to pass. Query within the witness using ENS and fit correction on all B
outcomes.
```

The contribution, if confirmed, is the coupling and its terminal invariants. It
is not a new failure posterior, active-search objective, optimal-design
criterion, adaptive-data estimator, or general constrained-subset solver.

## Prohibited Claims

```text
first active testing-and-learning framework;
first use of test failures for model repair;
first constrained or multiobjective active search;
first contextual failure prioritizer;
first adaptive linear-regression debiaser;
globally optimal discovery--correction allocation;
unbiased correction under deterministic finite-pool misspecification;
successful method before untouched generator-family confirmation.
```
