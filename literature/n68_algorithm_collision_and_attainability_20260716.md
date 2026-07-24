# N68 Algorithm Collision and Attainability Audit

Date: 2026-07-16

Decision: `REJECT_GENERIC_TRACKING_COMPOSITION; RETAIN_FINITE_ATTAINABILITY_AS_A_SHARP_CAVEAT`

## Question

Can a general-reader algorithm materially raise the paper's ceiling, rather
than restating confidence sequences, constrained Track-and-Stop, or sticky
tracking under new notation?

## Direct Collision Boundary

| Work | Already owns | Consequence for N68 |
|---|---|---|
| Garivier and Kaufmann, 2016 | Track-and-Stop, C-tracking, Chernoff stopping, asymptotically optimal best-arm identification | No novelty claim for tracking an estimated KL optimizer or GLR stopping |
| Howard et al., 2021 | Nonasymptotic time-uniform confidence sequences with shrinking widths | No novelty claim for an anytime reader confidence sequence |
| Camilleri et al., 2022 | Active learning under safety constraints | Safety-aware acquisition by itself is occupied |
| Wang et al., 2022 | Best-arm identification while satisfying unknown safety constraints during exploration | Unknown safety constraints plus pure exploration are occupied |
| Degenne et al., 2019 | Pure-exploration game algorithms with GLRT and finite-confidence guarantees | No novelty claim for replacing a max-min oracle with online game solving |
| Degenne and Koolen, 2019 | Nonconvex oracle-weight sets, failure of vanilla tracking, and asymptotically optimal Sticky Track-and-Stop | Nonconvex optimizer selection and sticky tracking are occupied |
| Carlsson et al., 2024 | Asymptotically optimal constrained Track-and-Stop and game algorithms for known linear end-of-time and anytime constraints | Constrained information allocation and terminal constraints are occupied |
| Das and Basu, 2026 | Constraint-adaptive stopping, optimistic feasible-set estimation, and asymptotically optimal pure exploration under unknown linear constraints | Unknown-constraint tracking and feasibility-aware stopping are occupied in convex linear geometry |
| Kiefer, 1961; Pukelsheim and Rieder, 1992 | Approximate real-weight designs versus exact integer-count designs, including asymptotically efficient rounding | Rational finite frequencies and approximate-to-exact rounding are classical, not N68 novelty |
| Filova and Harman, 2020 | Integer optimization for exact designs obtained from approximate designs | Computing an integer realization of a continuous design is occupied |

The papers are stored under `papers/n68/`; their source URLs and SHA-256 hashes
are recorded in `papers/n68/README.md` and `papers/pdf_manifest.csv`.

## Fatal Flaw in the Previous N68 Plan

The previous step 3 proposed mixing an information optimizer `q*` with a
strictly viable anchor `q0`, then tracking the mixture. This is false for the
paper's own ridge witness:

```text
R(1,0)       = 0.030863 < 0.1,
R(0,1)       = 0.049015 < 0.1,
R(1/2,1/2)   = 0.900922 > 0.1.
```

Thus two safe endpoints can have an unsafe convex mixture. A global safe
anchor does not produce a safe interiorization map in a nonconvex reader set.
Carlsson et al.'s constrained C-tracking explicitly relies on convex feasible
exploration policies, while Degenne--Koolen stickiness addresses a nonconvex
set of oracle weights, not a terminal fitted-reader constraint that can be
violated by averaging safe components.

## Surviving New Object

For deterministic action-conditional correction responses, every finite
terminal action frequency is rational. Define

```text
Delta_Q = {finite action-count frequencies},
Q_fin   = closure(Q_reader(rho) intersection Delta_Q),
I_fin   = sup_{q in Q_fin} inf_{m' != m} sum_a q_a KL(P_m^a || P_m'^a).
```

`I_fin` is the correction needed because the fitted reader is evaluated on the
same finite complete record that determines the action counts. Population
optimization over all real mixtures can select a viable point that no finite
stopped record can realize. The exact-versus-approximate design distinction is
classical; the surviving N68 point is narrower: a reader-induced nonconvex
safety set can violate the regularity under which its rounding loss vanishes.

The N68 ridge construction makes the gap strict. Its population optimum is an
isolated irrational viable fraction with information `2.649378`; all finite
safe records lie in a separate component whose best limiting information is
`0.854817`. The corresponding characteristic-time inflation is `3.099x`.

## Novelty Accounting

N68 may claim only:

1. a bounded mandatory-reader ridge instance has a strict
   population-versus-exact-design information gap because its nonconvex viable
   set contains an isolated irrational optimum;
2. the usual vanishing-rounding-loss intuition fails without rational-density
   or interior-approachability regularity; and
3. a component-preserving block-SPRT matches the corrected rate while the
   continuous population optimizer is unrealizable.

N68 must not claim novelty for confidence sequences, C-tracking, sticky
tracking, GLRT stopping, online game solving, safe best-arm identification,
constrained pure exploration, exact integer designs, or rounding approximate
designs.

## Algorithm Decision

Do not implement the earlier generic anchor-mixing algorithm. The
finite-attainability lower bound and matching block upper bound are now closed
by `PASS_N68_FINITE_ATTAINABILITY`, but this cannot by itself carry an
algorithmic novelty claim. A later general stochastic-reader algorithm is
admissible only if it uses one of:

- direct optimization over a certified inner component;
- a component-preserving interiorization/retraction map; or
- a pilot-commit block design whose transition cost is lower order.

Any such theorem must state a rational-density or interior-approachability
condition. Without it, optimizing over the full population viable set is
incorrect.

The next algorithmic gate must also separate itself from Das--Basu: novelty can
only come from an unknown, reader-induced, potentially disconnected feasible
set and from handling transitions between components without deleting earlier
complete records. Unknown linear constraints and an adaptive feasible-set
stopping rule are already occupied.

## Scope Warning

The isolated irrational witness is a sharp counterexample, not a prevalence
claim. Its role is to expose a missing regularity condition and a real failure
of unrestricted population-mixture optimization. The main paired interval is
rationally dense, so its existing exact theorem is unaffected.
