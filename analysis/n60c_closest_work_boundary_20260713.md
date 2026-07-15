# N60C Closest-Work Boundary

Date: 2026-07-13  
Status: literature gate for the claim reset

## Direct Ownership

| Line | Representative work | Already owns | Prohibited claim here |
|---|---|---|---|
| Active search | Garnett et al. 2012; Jiang et al. 2017 | Maximizing positive discoveries under a label budget, including nonmyopic search | First budgeted failure discovery |
| Diverse/constraint search | Nguyen and Garnett 2023; Malkomes et al. 2021 | Diverse target discovery and coverage of satisfactory multiobjective regions | First constrained or coverage-aware search |
| Pareto active learning | Zuluaga et al. 2013; Crepon et al. 2024 | Actively identifying multiobjective Pareto sets | Learning or plotting a Pareto frontier as novelty |
| Active testing plus learning | Yu et al. 2023 | One annotation budget for active testing, learning, feedback, and unbiased risk estimation | First shared testing--learning budget |
| Contextual test prioritization | Wang et al. 2021 | Failure ranking from prior tested correctness and neighborhood context | First learned failure score |
| Adaptive-data learning | Bibaut et al. 2021; Nie et al. 2018; Zhan et al. 2022 | Importance weighting, debiasing, and risk minimization under adaptive collection | First correction for adaptive sampling |
| Active risk control | Xu et al. 2024 | Active labels with finite-sample anytime-valid risk control | First active risk certificate |
| Optimal/F-design | Fontaine et al. 2021; Agarwal et al. 2024 | Linear G/A design and nonlinear function-class-relative F-design | New information or nonlinear design criterion |
| Exact constrained design | Sagnol and Harman; Harman and Rosa; Hendrych et al. | Exact mixed-integer optimal design under linear/conic constraints | Novelty from using an exact solver |
| Failure-to-repair systems | HiBug2, AuditDM, cost-aware contextual failure discovery, ATL | Discovered/tested failures reused for feedback or repair | First audit-to-repair loop |

Local source records are in `papers/n28`, `papers/n55`, `papers/n56`,
`papers/n59`, and `papers/n60`.

## Candidate Object Not Directly Owned

The search did not identify a paper that defines the following complete object:

```text
For one finite pool and one declared downstream correction reader/class,
quantify the maximum expected failure discovery attainable by a size-B audit
set whose queried outcomes are sufficiently informative for that reader;
report the gap to unconstrained discovery as the price of reuse; separate that
intrinsic price from failure-score estimation regret; and return a certificate
or abstention rather than claiming universal joint superiority.
```

This is not proof of global novelty. It is the surviving intersection after
removing the components already owned by the literature.

## Formal Boundary

Let `p_i` be a failure probability and `F` a declared finite correction
function class. Borrow the F-condition number `V_F(S)` from Agarwal et al. For
budget `B`, define

```text
V*_B(F)          = min_{|S|=B} V_F(S)
D*_B(p)          = max_{|S|=B} sum_{i in S} p_i
D^reuse_B(kappa) = max sum_{i in S} p_i
                   subject to |S|=B and V_F(S) <= kappa V*_B(F)
Pi_B(kappa)      = D*_B(p) - D^reuse_B(kappa).
```

`Pi_B` is the proposed reader-conditioned price of reusing an audit set. The
F-condition number, its correction implications, active search, and adaptive
risk estimators are borrowed. The candidate contribution is the dual-use price,
its exact finite-pool certification, and the decomposition

```text
observed loss = intrinsic reuse price + failure-score estimation regret.
```

## Required Theory

1. **Zero-price characterization.** `Pi_B(kappa)=0` exactly when a
   discovery-optimal set intersects the `kappa`-sufficient family.
2. **Finite-class exact encoding.** At fixed `v`, every F-condition constraint
   is linear in binary set indicators because

   ```text
   h(x)^2 <= v [nu0(h) + B^{-1} sum_i z_i h(x_i)^2]
   ```

   for each function difference `h` and reference point `x`.
3. **Score-regret separation.** If `max_i |p_hat_i-p_i| <= epsilon`, optimizing
   `p_hat` over the same certified family loses at most `2 B epsilon` expected
   discoveries relative to the true certified optimum.
4. **Nontrivial divergence.** Give a family with maximal price and a family
   with zero price under the same budget, rather than another statement that
   two arbitrary objectives may differ.
5. **Reader scope.** Any correction guarantee must state realizability or
   misspecification slack, deployment reference, and the exact reader class.

## Prohibited Positioning

```text
first Pareto audit;
first active risk control;
first nonlinear experimental design;
first shared test-and-learn budget;
unbiased correction from deterministic failure search;
reader-agnostic support certificate;
universally superior discovery--correction selector;
successful algorithm before an untouched confirmation passes.
```

## Literature Decision

The proposed price-of-reuse object survives this search narrowly. A generic
weighted sum, F-design sampler, Pareto plot, or exact solver does not. The paper
earns a higher ceiling only if it supplies the decomposition theorem and a
certificate whose empirical interpretation survives both ResComp and VAR.
