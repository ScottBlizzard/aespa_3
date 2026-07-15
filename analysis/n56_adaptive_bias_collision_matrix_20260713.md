# N56 Adaptive-Bias Collision Matrix

Date: 2026-07-13

## Result That Forces the Pivot

N55 achieved exact query-time feasibility but failed correction. Across 76
terminal selections it had zero support gaps, reader fallbacks, hidden-label
violations, and accepted solver `UNKNOWN` states. It nevertheless exceeded the
static partition completion by more than `+0.02` pooled or worst-system false
risk at multiple ResComp and VAR budgets. The missing object is therefore not
another coverage constraint: the outcome-adaptive policy can choose an atypical
representative inside every covered cell.

## Direct Collisions

| Work | Established result | Collision with N56 | Remaining requirement |
|---|---|---|---|
| Nie et al., AISTATS 2018 | adaptively collected means can be systematically biased; selective-inference debiasing | adaptive-data bias and post-selection correction are not novel | isolate the audit-specific finite-pool mechanism and compare against their implication |
| Deshpande et al., arXiv v5 2020 | W-decorrelation controls bias/variance in adaptive linear models without exact propensities | a decorrelated adaptive residual regressor is an established alternative | N56 must either implement it as a baseline or justify the stronger honest-anchor boundary |
| Kato et al., NeurIPS 2021 | adaptive doubly robust estimation and adaptive-fitting for dependent samples | DR and sample splitting are occupied | honest labels alone are not novelty; only the exact shared-budget coupling may remain |
| Zhan et al., UAI 2022 | active-learning dataset shift and importance-weighted mitigation | active labels as biased training data is established | do not sell N55's diagnosis as a new general observation |
| Imberg et al., AISTATS 2020 | prediction-error-optimal probabilistic sampling for unbiased active learning | nonzero randomized support and risk-oriented sampling are established baselines | compare against unbiased sampling when the budget permits stable propensities |
| Vanderschueren et al., ICML 2023 | informative sampling as covariate shift for longitudinal treatment forecasting; inverse-intensity weighting | treatment-outcome sampling bias and inverse weighting are occupied | distinguish paired intervention-audit queries and terminal correction training |
| Kremer et al., AISTATS 2018 | expected-model-change active label correction with importance weighting | repair-aware acquisition and weighting are occupied | include it or an auditable specialization as a closest baseline |
| Fontaine et al., ICML 2021 | online A-optimal active linear regression | adaptive information design is occupied | the static anchor must be presented as borrowed design machinery |
| N30/N34 in this project | positive-support dual streams and clipped IPW do not pass the all-budget gate; fixed 25/50/75 allocations fail | another ratio or clipped-weight sweep is not justified | anchor size must come from a frozen correction bound and be tested once |

## Candidate Contribution Boundary

The only candidate contribution left after collision checking is:

```text
Within one expensive paired-intervention label budget, compute the smallest
outcome-independent anchor whose frozen residual information matrix certifies a
declared correction error bound. Spend all remaining slots on outcome-adaptive
failure search, accepting a search query only when an exact terminal completion
containing the anchor and satisfying deployment groups remains verified.
Correction uses anchor outcomes only; adaptive outcomes are scored as discoveries
but cannot change the correction training set.
```

This is a joint systems/statistical object, not a new debiasing estimator, a new
optimal-design criterion, or a new constrained-search primitive. It becomes a
method contribution only if it beats an optimized full-budget static design and
the closest adaptive-bias baselines on untouched generator families.

## Algorithm Decision

N56 will first test residual attainability under leave-one-generator-family-out
source transfer. The source model is necessary because N55 showed that raw scalar
effects are too heterogeneous for a low-budget partition median. If the frozen
source model makes residuals low-dimensional, N56 will use an honest optimized
anchor and a bounded robust linear residual reader. If source transfer fails,
there is no defensible information certificate and acquisition work stops.

Raw or clipped IPW is not the primary route because N30 already measured severe
effective-sample-size collapse. W-decorrelation and adaptive DR remain mandatory
literature baselines, but neither is assumed to solve deterministic finite-pool
model misspecification at budgets as low as five.

## Prohibited Claims

```text
first demonstration of adaptive-sampling bias;
first debiasing method for adaptive data;
first honest or doubly robust active learner;
first constrained optimal design;
first completion-preserving or nonmyopic active search;
unbiased correction without a stated stochastic/finite-population model;
global novelty before a broader search and fresh-family success.
```
