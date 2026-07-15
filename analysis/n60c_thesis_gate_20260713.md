# N60C Thesis Gate

Date: 2026-07-13  
Decision scope: choose the next paper identity before another experiment

## Gate Criteria

A candidate must satisfy all five criteria:

```text
one counterintuitive main claim;
a formal object beyond a metric relabeling;
an algorithm whose output follows from that object;
an explicit falsification/abstention rule;
evidence possible in at least two independent system families.
```

Primary contribution as a benchmark, warning catalogue, or heuristic selector
is an automatic rejection.

## Candidate A: Universal Joint Selector

Claim: one acquisition policy improves discovery and correction over search and
representative design at every budget and for every reader.

| Dimension | Assessment |
|---|---|
| Counterintuitive claim | Strong if true |
| Formal depth | Could be strong |
| Existing evidence | Rejected by N53, N55, N58, N59B, and N60A |
| Closest-work risk | Very high: CAS, ATL, adaptive ERM, OED, F-design |
| Honest next step | None without ignoring registered failures |

Decision: **REJECT**. Continuing this identity would turn reader reversal and
score misspecification into hidden tuning.

## Candidate B: Reader-Conditioned Price of Reuse

Claim: an audit set optimized to prove failure has a measurable, reader-relative
price when the same outcomes must train correction. This price can be separated
from failure-score error and exactly certified on a finite pool; when the score
or reader assumptions are insufficient, the algorithm abstains from a reuse
claim.

| Dimension | Assessment |
|---|---|
| Counterintuitive claim | Strong: high discovery can be certifiably expensive as training evidence |
| Formal depth | Strong if price, exact encoding, and score-regret theorem hold |
| Algorithmic object | Exact certified frontier plus abstention, not another scalar heuristic |
| Existing evidence | N28--N60 supply conflict, reader reversal, and estimator failure |
| Closest-work risk | Moderate but separable only at the dual-use price/decomposition intersection |
| Empirical risk | The finite reader class may not predict realized correction |

Decision: **SELECT FOR FEASIBILITY TEST**. This is the only candidate that
explains all current failures instead of hiding one side of them.

## Candidate C: Scoped Negative Principle

Claim: failure discovery and correction are distinct same-budget utilities;
their optima can separate, and two natural support hypotheses fail transfer.

| Dimension | Assessment |
|---|---|
| Counterintuitive claim | Strong and memorable |
| Formal depth | Moderate: specified-learner existence construction |
| Algorithmic object | None retained |
| Existing evidence | Strongest and already integrated |
| Closest-work risk | Moderate: can be reduced to adaptive sampling bias |
| Venue ceiling | Defensible AAAI weak accept; limited general-ML ceiling |

Decision: **KEEP AS CANONICAL FALLBACK**. If Candidate B fails its viewed-data
gate, stop method development and submit this identity after final paper QA.

## Selected Main Line

```text
Problem:
  One expensive intervention outcome is counted as a discovered failure and
  then reused as correction data.

Surprise:
  The best evidence that a system fails can have a positive, reader-dependent
  price as evidence for learning how to correct it.

Formal object:
  Pi_B^F(kappa), the discovery yield lost when a size-B set must satisfy a
  declared reader-class support condition.

Decomposition:
  realized shortfall = intrinsic price of reuse + score-estimation regret.

Algorithm:
  compute a finite-pool certified reuse frontier; optimize only inside its
  declared support family; abstain when score or reader coverage is unresolved.

Evidence:
  exact controlled constructions, FI-Bench/EpiCF conflict, independent
  ResComp/VAR diagnosis, and physical premise validation.
```

## Theory Acceptance Gate

Candidate B is not promoted into the manuscript unless all hold:

1. The score-regret theorem and exact finite-class encoding have complete
   proofs, including ties and infeasible support thresholds.
2. The reader condition is explicitly borrowed from F-design and not presented
   as new.
3. `Pi_B` is shown to distinguish two pools with equal discovery prevalence but
   different reusable support; otherwise it is only a renamed constrained
   optimum.
4. Misspecification yields an explicit abstention condition rather than a
   hidden empirical caveat.
5. The viewed-data diagnostic shows that intrinsic price and estimator regret
   are empirically distinguishable in both reader families.

## Empirical Acceptance Gate

The first diagnostic may use only immutable N53 caches. It must freeze one
development-only finite correction class and report, per reader and budget:

```text
unconstrained oracle discovery;
oracle discovery under the F-support threshold;
estimated-score discovery under the same threshold;
intrinsic price and estimation regret;
F-condition and realized held-out reader error;
solver optimality and all input hashes.
```

Proceed only if the support condition tracks realized reader error in both
families and the decomposition is nondegenerate. A favorable discovery number
alone cannot pass.
