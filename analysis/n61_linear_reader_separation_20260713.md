# N61 Linear-Reader Discovery--Correction Separation

Date: 2026-07-13  
Status: proof upgrade; no empirical claim or fresh data

## Proposition

Fix any audit budget `B >= 1`, desired gap `G > 0`, and ridge parameter
`lambda >= 0`. There is a finite pool of `2B` intervention claims for which:

1. the size-B discovery optimum is unique;
2. a standard linear ridge correction reader trained on that set has deployment
   squared risk at least `G` above a same-budget representative set.

The result holds for conventional ridge with an unpenalized intercept. It also
holds for no-intercept ridge, with an explicit lambda-dependent gap.

## Construction

The candidate claims are

```text
A = {f_1,...,f_B,r_1,...,r_B}.
```

The audited forecaster claims effect `M` on every candidate. For each failure
probe `f_j`, the true effect is zero, its correction feature is `0 in R^B`, and
its false-claim label is one. For each representative probe `r_j`, the true
effect is `M`, its correction feature is standard basis vector `e_j`, and its
false-claim label is zero. Deployment is uniform over `(e_j,M)`, `j=1,...,B`.

Only the `f_j` are failures. Therefore the only size-B set with discovery `B`
is

```text
S_F = {f_1,...,f_B}.
```

The same-budget representative set is

```text
S_R = {r_1,...,r_B}.
```

## Ridge with Unpenalized Intercept

Use the conventional objective

```text
min_{a,beta} sum_{(x,y) in S} (y-a-x^T beta)^2
             + lambda ||beta||_2^2,
```

with the minimum-norm slope convention at `lambda=0`.

On `S_F`, all features and targets are zero. The fitted intercept and
minimum-norm slope are both zero, so every deployment prediction is zero and

```text
R(S_F) = M^2.
```

On `S_R`, all targets equal `M`. The pair `(a,beta)=(M,0)` has zero residual
and zero penalty, hence is optimal for every `lambda >= 0`. It predicts `M` on
every deployment point, so

```text
R(S_R) = 0.
```

Choosing `M > sqrt(G)` yields `R(S_F)-R(S_R)=M^2>G`.

## No-Intercept Sensitivity

For the objective

```text
min_beta sum_{(x,y) in S} (y-x^T beta)^2 + lambda ||beta||_2^2,
```

the failure-set minimum-norm solution is still zero. On `S_R`, each coordinate
is observed once, so

```text
beta_j = M/(1+lambda).
```

Consequently,

```text
R(S_F) = M^2,
R(S_R) = M^2 [lambda/(1+lambda)]^2,
gap    = M^2 (1+2 lambda)/(1+lambda)^2.
```

The coefficient is positive for every fixed finite `lambda >= 0`. Choosing

```text
M > sqrt(G (1+lambda)^2/(1+2 lambda))
```

makes the gap exceed `G`.

## Scope

This removes the artificial coordinate-lookup learner from the paper. It still
does not prove that every learner, deployment distribution, or real audit pool
must exhibit a gap. A learner with the correct structural invariance or extra
representative labels may align the objectives. The empirical sections retain
the responsibility for showing that the separation occurs for realistic
readers and nonmyopic search.

## Reviewer Consequence

The N49 objection changes from

```text
the theorem is an artifact of a coordinate-lookup learner
```

to the narrower and correct objection

```text
the theorem is a worst-case finite construction for a standard linear reader,
not a necessary-and-sufficient characterization for all readers.
```

That remaining limitation must stay explicit.
