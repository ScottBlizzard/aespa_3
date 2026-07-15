# N62 Linear Alignment Characterization

Date: 2026-07-13  
Status: `PASS_CHARACTERIZATION_GATE`  
Scope: noiseless, well-specified, no-intercept linear ridge reader

## Question

N61 proves that discovery and correction can separate for a standard ridge
reader. N62 asks for a non-tautological condition explaining when the two
objectives align or diverge. The answer must name the information directions
needed by the correction reader rather than merely compare `argmax D` and
`argmin R`.

## Exact Risk Identity

Let queried correction features form matrix `X_S`, let

```text
A_S = X_S^T X_S,
y_S = X_S theta,
Sigma = E_P[x x^T],
```

and fit the no-intercept ridge reader

```text
beta_hat_S = argmin_beta ||X_S beta - y_S||_2^2
                         + lambda ||beta||_2^2.
```

For `lambda > 0`, the normal equations give

```text
beta_hat_S = (A_S + lambda I)^(-1) A_S theta,
beta_hat_S - theta = -lambda (A_S + lambda I)^(-1) theta.
```

Therefore the exact deployment squared risk is

```text
R_lambda(S)
  = lambda^2 theta^T (A_S + lambda I)^(-1)
      Sigma (A_S + lambda I)^(-1) theta.                 (N62.1)
```

At `lambda=0`, the minimum-norm reader has

```text
beta_hat_S = A_S^+ A_S theta,
R_0(S) = theta^T P_null(A_S) Sigma P_null(A_S) theta.    (N62.2)
```

Thus regularized risk depends on information only through the deployment- and
target-weighted directions seen by the reader.

## Shared-Eigenbasis Characterization

Assume the candidate information matrices and deployment covariance share an
orthonormal eigenbasis `U`. Write

```text
U^T A_S U = diag(a_S,1,...,a_S,d),
U^T Sigma U = diag(sigma_1,...,sigma_d),
vartheta = U^T theta.
```

Then (N62.1) becomes

```text
R_lambda(S)
  = sum_k sigma_k vartheta_k^2
      [lambda / (a_S,k + lambda)]^2.                    (N62.3)
```

For `lambda=0`, the bracket is interpreted as `1{a_S,k=0}`. A direction is
reader-relevant exactly when `sigma_k vartheta_k^2 > 0`.

Equation (N62.3) is an exact pairwise characterization in this tractable class:
for equal-budget sets `S` and `T`, `S` has no larger risk if and only if the sum
of their weighted directional shrinkage differences is nonpositive.

## Corollary 1: A Sufficient Alignment Condition

If

```text
a_S,k >= a_T,k
```

for every reader-relevant direction and every equal-budget competitor `T`, then
`S` is correction-optimal. For `lambda>0`, strict dominance in one relevant
direction makes the risk inequality strict. At `lambda=0`, strict improvement
occurs when dominance changes a relevant direction from unobserved to observed.

This becomes a discovery--correction alignment condition. Suppose there are
exactly `B` false claims at budget `B`, features load only on the common
eigenbasis, and every false candidate contributes at least as much squared
loading as every valid candidate in every reader-relevant direction. The
failure set is the unique discovery optimum. Replacing any omitted false claim
with an included valid claim cannot increase information in a relevant
direction, so the failure set coordinatewise dominates every size-`B` set and
is also correction-optimal.

The condition is strong but substantive: alignment requires failure membership
to be comonotone with correction information in all deployment-relevant target
directions, not merely with generic diversity or total variance.

## Corollary 2: A Missing-Direction Separation

Let the unique discovery set `S_F` and a representative set `S_R` have identical
information on all reader-relevant directions except `k`. If

```text
a_F,k = 0,
a_R,k = a > 0,
sigma_k vartheta_k^2 > 0,
```

then

```text
R_lambda(S_F) - R_lambda(S_R)
  = sigma_k vartheta_k^2
      {1 - [lambda/(a+lambda)]^2} > 0.                  (N62.4)
```

At `lambda=0`, the gap is exactly `sigma_k vartheta_k^2`. Scaling the target
coordinate makes the gap arbitrary. This identifies the failure mechanism:
the discovery set omits a direction that has both deployment mass and target
energy for the named reader.

## N61 as a Special Case

For the N61 no-intercept construction,

```text
a_F,k = 0,
a_R,k = 1,
sigma_k = 1/B,
vartheta_k = M,
```

for all `k`. Summing (N62.4) over `B` directions gives

```text
M^2 (1 + 2 lambda)/(1 + lambda)^2,
```

exactly the N61 no-intercept sensitivity. The conventional-intercept N61 result
remains stronger for that construction because its representative risk is zero
for every fixed `lambda`.

## Executable Audit

`scripts/test_n62_linear_alignment_characterization.py` contains 37 passing
tests. They verify:

- the general matrix identity against actual sklearn Ridge fits;
- singular minimum-norm behavior at `lambda=0`;
- the shared-eigenbasis formula;
- coordinatewise dominance with zero deployment mass and zero target energy;
- the false-versus-valid comonotonicity exchange argument;
- the exact missing-direction gap; and
- recovery of the N61 no-intercept formula over multiple budgets and penalties.

The reusable implementation is `src/linear_alignment.py`.

## Gate Decision and Scope

N62 passes both preregistered requirements: it gives a nontrivial sufficient
alignment condition and an explicit deployment-direction divergence corollary.
It may replace weaker theory prose in the manuscript.

The result is not a general characterization for arbitrary nonlinear readers,
noncommuting design matrices, noise, adaptive target drift, or misspecified
representations. It explains why a named linear reader aligns or fails; it does
not convert the rejected ICAS or RCAS branches into successful methods.

