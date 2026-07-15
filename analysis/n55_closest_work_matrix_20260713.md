# N55 Closest-Work and Novelty Collision Matrix

Date: 2026-07-13

## Search Decision

The search covered primary papers on nonmyopic active search, constrained
active search, exact and approximate optimal design, matroid/group constraints,
safety-constrained active learning, and robust regression. Eight additional
PDFs and their SHA-256 hashes are stored under `papers/n55/`; earlier closest
papers are cross-referenced rather than duplicated.

The candidate N55 method is not novel because it uses CP-SAT, G/E-optimality,
group constraints, Huber regression, or nonmyopic search. Every one of those
ingredients is established. The phrase `prefix-extendible` also collides with
the distinct optimization term `k-extendible system`; paper-facing text should
use `completion-preserving` unless it explicitly distinguishes the definitions.

## Collision Matrix

| Work | Owns | Direct collision | What remains open here |
|---|---|---|---|
| Jiang et al., ICML 2017 | efficient horizon-aware nonmyopic active search | N55 cannot claim nonmyopic discovery | make discovery share one intervention-label budget with a certified correction design |
| Malkomes et al., ICML 2021 | constrained active search for satisfactory multiobjective configurations | `constrained active search` is not novelty | constraint concerns the downstream learner trained on selected outcomes, not queried-item desirability |
| Bae et al., ICLR 2025 | uncertainty-weighted generalized coverage across label budgets | informative/representative interpolation is occupied | exact terminal learner certificate plus prospective audit-to-correction evaluation |
| Fontaine et al., ICML 2021 | online A-optimal active linear regression | information design and online sampling are occupied | simultaneous rare-failure yield and same-label correction under completion constraints |
| Sagnol and Harman, AoS 2015 | exact MISOCP D-design and conic A/G/I variants with linear constraints | exact constrained optimal design is occupied | outcome-adaptive search constrained by a frozen design threshold |
| Harman and Rosa, 2024 | exact MILP A/I/G/MV design with variance/covariance constraints | MILP correction design is occupied | retaining a verified downstream-design completion after every adaptive search query |
| Hendrych et al., 2025 | mixed-integer convex OED with branch-and-bound over original polytopes | solver architecture and integer OED are occupied | the audit-specific joint objective and evidence protocol |
| Brown et al., 2024 | near-optimal minimum-eigenvalue selection under matroid constraints | E-optimality plus combinatorial constraints is occupied | no E-optimal novelty; only learner-aligned use inside adaptive failure search |
| Camilleri et al., NeurIPS 2022 | adaptive design for best-arm identification with unknown safety constraints | learning an objective under constraints is occupied | terminal correction-data quality rather than arm-level safety feasibility |
| Norman et al., AISTATS 2023 | Huber robust regression under general bounded/sub-Gaussian feature settings | robust regression is occupied | query selection that certifies the assumptions/design needed by the frozen reader |
| Wang et al., ICML 2025 | one-pass Huber estimation in heavy-tailed linear bandits | Huber sequential updates are occupied | intervention-effect correction and failure discovery from the same labels |
| Lee and Oh, ICML 2026 | solver-certified MILP and lifted near-G-optimal combinatorial design | certified approximation and combinatorial G-design are occupied | completion-preserving coupling to rare-failure search, if empirically successful |
| Adaptive/k-extendible-system literature | approximation under downward-closed combinatorial systems | the word `extendible` has established technical meaning | use an explicit completion-witness definition and avoid terminology claims |

## N53 Diagnosis That Changes N55

N53's 40-step residual target is not a viable foundation. With all 100 pool
labels, the frozen trajectory readers remain numerically unstable and do not
deliver useful continuous correction. In contrast, a group-free ExtraTrees
model trained on all scalar true mean effects reaches false-claim rates 0.089
for ResComp and 0.070 for VAR; full-label false-claim AUC is 0.966 and 0.989.

This does not rescue N53. Replaying its frozen selections through the scalar
reader still leaves CP-ENS above exact k-center by more than `+0.02` at some
budgets. It establishes only that scalar effect correction is attainable and
that acquisition, not target impossibility, is then the remaining bottleneck.

## Surviving Candidate Contribution

The narrow contribution that is not directly found in the searched papers is:

```text
Given a single expensive paired-intervention label budget, adaptively maximize
cumulative false-claim discoveries while every accepted query retains a
verified terminal completion satisfying deployment groups and a frozen
scalar-effect correction-design threshold; then train the declared correction
head only on those queried outcomes and test once on untouched generator
families.
```

This is currently an inference from the collision matrix, not proof of global
novelty. It becomes paper-worthy only if all of the following hold:

1. the terminal criterion has a valid error-bound interpretation for the exact
   correction head and stated bounded-effect assumptions;
2. the implementation never treats solver `UNKNOWN` as feasible and every
   accepted prefix carries a verified completion witness;
3. it beats static G/E-design, exact group k-center, ENS, failure-mass herding,
   N53 CP-ENS, and the closest sequential-design baseline;
4. discovery improves at every budget without violating pooled or worst-family
   scalar-effect correction gates;
5. one generator-family prospective confirmation passes with zero retuning.

Without these conditions, the safe contribution remains the discovery--
correction conflict plus a sequence of falsified natural remedies. The method
must not be sold as a novel combination merely because its ingredients are
assembled in one solver.

## Design Consequence

The first N55 prototype should use a learner-aligned scalar-effect risk such as
maximum ridge leverage/G-risk in a frozen low-dimensional feature map. The
terminal threshold can be relative to a static constrained design computed on
query-time features. A nonlinear tree reader may be retained as sensitivity,
but its performance cannot be used to justify a linear information theorem.

Before new data, run retrospective N53 development only to answer two questions:

```text
Can a selected-label-only scalar correction head attain the full-label trend?
Can a completion-preserving G-risk witness remove CP-ENS's >+0.02 adverse cells
without collapsing discovery below 80% of ENS?
```

If either answer is no, do not generate a new reserve.
