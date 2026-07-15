# N57 Shared-Affine Honest-Anchor Theory

Date: 2026-07-13

## Declared Correction Model

For a target unit with known deployment group `g in {1,...,G}`, let `z_i` be
the query-time predicted mean intervention effect after centering and scaling on
the unlabeled target pool. N57 declares

```text
tau_i = b_g + beta z_i + epsilon_i,
phi_i = [e_g, z_i] in R^(G+1).
```

Group identity is a target-unit fixed effect. It is not used to transfer a raw
effect from another dynamic system. The primary implementation uses ridge alpha
1.0 and reports model misspecification empirically; the finite-rank statements
below concern the unregularized design.

## Lemma 1: Determinant Decomposition

For a selected set `S`, let `n_g` be its count in group `g`, `s_g` the sum of
its `z` values, and `q` the sum of squared `z` values. If every `n_g > 0`, then

```text
det(Phi_S^T Phi_S)
  = (product_g n_g)
    * sum_g sum_{i in S_g} (z_i - mean_g(S))^2.
```

Proof: order the columns as the `G` group indicators followed by `z`. The Gram
matrix has block form

```text
[ diag(n_g)   s ]
[    s^T      q ].
```

Apply the Schur-complement determinant identity. The scalar complement is
`q - sum_g s_g^2/n_g`, which is the total within-group sum of squares.

Consequence: the design is full rank if and only if every group is represented
and at least one group contains two distinct predicted effects.

## Lemma 2: Exact One-Dimensional Group Design

For a fixed group and a fixed selected count `r`, a subset maximizing
within-group sum of squares consists of `k` smallest and `r-k` largest `z`
values for some `k in {0,...,r}`.

Exchange argument: relative to the selected mean, replacing a selected point on
the upper side by a larger omitted point cannot decrease the sum of squares;
the analogous statement holds on the lower side. Repeating exchanges leaves
only lower and upper tails. Enumerating `r+1` tail splits therefore finds the
group optimum. With Lemma 1, enumerating feasible group-count vectors yields an
exact D-optimal set for the declared shared-affine model under group-count
bounds. This is a special-case exact design result, not a new general OED
algorithm.

## Proposition 1: Minimum Dual-Purpose Budget

Any outcome-independent anchor that identifies all `G+1` shared-affine
parameters without a prior requires at least `G+1` labels. If at least one query
is to remain outcome-adaptive, then

```text
B >= G + 2.
```

Proof: an anchor with fewer than `G+1` rows has rank at most its row count and
cannot identify a `G+1` dimensional parameter. Reserving one additional adaptive
query gives the stated integer lower bound.

For N53/N57, `G=4`; B5 cannot simultaneously provide a full-rank honest anchor
and a discovery-adaptive query. N57 therefore starts at B10. Ridge can produce a
number below the rank threshold, but its error then contains unidentifiable
prior bias, so it does not invalidate the proposition.

## Proposition 2: Honest Membership

Let `A_B` be computed from query-time `z`, groups, and reference features before
any pool outcome is observed. Query all labels in `A_B` first. Let later queries
be any history-adaptive policy restricted to terminal group feasibility. Then
membership in the primary correction training set is independent of all pool
outcomes, and changing labels outside `A_B` cannot change its fitted parameters.

This is a design-level insulation result. It does not imply unbiased prediction
under model misspecification.

## Proposition 3: Precision-Relative Anchor

Let `D_B` be the exact full-budget D-design from Lemmas 1--2 and define ridge
G-risk on the fixed transductive reference set `R` by

```text
G_lambda(S) = max_{x in R} phi_x^T
              (lambda I + Phi_S^T Phi_S)^(-1) phi_x.
```

For frozen efficiency `eta=0.8`, N57 chooses the smallest `m in [G+1,B-1]`
whose exact size-`m` D-design satisfies

```text
G_lambda(A_m) <= G_lambda(D_B) / eta.
```

Under a correctly specified homoskedastic linear model, the variance term of
the anchor prediction bound is therefore at most `1/eta = 1.25` times the
corresponding full-design G-risk term. Ridge bias and residual scale remain
explicit and are not certified by this relative design condition.

## Proposition 4: Completion-Preserving Search

Suppose an anchor satisfies terminal group upper bounds. At each adaptive step,
admit a candidate only when the remaining slots can still meet every group lower
bound without exceeding any upper bound. For partitioned group quotas, the
necessary count inequalities are also sufficient: remaining choices from one
group do not consume capacity in another. Therefore every accepted prefix has a
terminal completion and the final size-B set satisfies all group bounds.

No solver `UNKNOWN` state is involved in this special-case completion test.

## Discovery Bound

Relative to an unconstrained B-query policy, reserving `|A_B|` anchor positions
can lose at most `|A_B|` discoveries because every query contributes at most one
discovery. No approximation ratio or tighter nonmyopic regret claim is made.

## Claim Boundary

N57 does not claim a new D-optimal-design criterion, active-search objective,
sample-splitting principle, or adaptive-data debiasing estimator. Its candidate
contribution is limited to the shared intervention-audit budget: a precision-
relative minimum honest calibration anchor coupled to completion-preserving
rare-failure search, with both utilities evaluated on untouched outcomes.
