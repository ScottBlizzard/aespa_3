# N59B Dual-Score Information-Witness Search

Date frozen: 2026-07-13

## Objects

For the five-dimensional shared-affine feature `phi=[e_g,z]`, let `D_B` be the
exact full-budget D-design under the frozen group quotas. On the pool plus test
query-time reference set, define

```text
D-eff(S) = (det(Phi_S^T Phi_S) / det(Phi_D^T Phi_D))^(1/5),
G-ratio(S) = G_1(S) / G_1(D_B),
G_1(S) = max_x phi_x^T (I + Phi_S^T Phi_S)^(-1) phi_x.
```

The terminal certificate is `D-eff(S)>=0.8` and `G-ratio(S)<=1.25`. These are
the standard root-determinant efficiency and the same ridge G-risk ratio already
used in N57/N58. They are not tuned on N59 outcomes.

Each candidate has two Beta-smoothed 25-NN failure probabilities in the frozen
N53 search representation:

```text
p0(i): development labels only;
pt(i): development plus outcomes queried before step t.
```

## Algorithm

Initialize the complete terminal witness `W_0=D_B`. At query step `t`, consider
only pairs with outgoing `j in W_t` not yet queried and incoming `i` outside
`W_t` in the same deployment group. The exchange is score-admissible when

```text
p0(i) >= p0(j),
pt(i) >= pt(j),
at least one inequality is strict.
```

It is certificate-admissible when replacing `j` by `i` retains both information
thresholds. Among admissible exchanges choose the largest lexicographic tuple

```text
(min(delta p0, delta pt), delta p0 + delta pt,
 delta p0, delta pt, -incoming_index, -outgoing_index).
```

Apply at most one exchange per query step. Then use full-candidate ENS to rank
all unqueried points, but query only the highest-ranked point currently in the
witness. Reveal that point's failure label and continue. All B queried outcomes
fit `Ridge(alpha=1, fit_intercept=False)` on the shared-affine feature.

## Proposition 1: Prefix Extendibility

Every queried prefix is contained in a complete size-B witness satisfying the
declared group and information certificates. This holds initially by definition.
An accepted exchange cannot remove a queried point and is explicitly checked on
the complete replacement set. Querying a point already in the witness does not
change the witness. Induction proves the claim. At step B, the size-B queried
prefix equals the witness.

## Proposition 2: Group Preservation

Every exchange is within one deployment group. Therefore the witness group-count
vector is identical to the exact static design's vector at every step, and all
frozen lower and upper quotas remain satisfied.

## Proposition 3: Belief-Space Non-Regret of an Exchange

For either frozen or current probabilities, an accepted exchange weakly
increases the sum of scores over the complete witness. This follows immediately
because only `j` is removed and only `i` is added, with nonnegative score
difference under both beliefs. At least one sum increases strictly.

This is not a realized-discovery guarantee: both failure beliefs can be
misspecified. It only prevents the search from knowingly sacrificing the static
witness under either declared model.

## Proposition 4: Label Access

At step t, `p_t` and ENS use development outcomes and the first t queried pool
outcomes only. Information certificates use predicted effects, groups, and the
query-time reference set. Consequently, changing every never-queried pool label
cannot change the returned order.

## Complexity Boundary

There are at most `B(100-B)` candidate exchanges per step before same-group and
score-dominance filtering. Each surviving pair requires only five-dimensional
determinant and ridge-leverage checks. N59B claims no global subset optimum; the
one-exchange rule is part of the frozen algorithm, not an approximation theorem.

## Claim Boundary

The propositions certify feasibility and model-facing non-regression, not
correction accuracy or realized failure discovery. Both utilities require the
registered retrospective falsification and then untouched-family confirmation.
