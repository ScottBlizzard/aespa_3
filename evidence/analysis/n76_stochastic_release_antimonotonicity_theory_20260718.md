# N76 Stochastic Release Antimonotonicity Theory

Date: 2026-07-18

Status: `THEORY_FROZEN_BEFORE_FORMAL_EXECUTION`

## 1. Problem

Let `theta in {-1,+1}`. Both actions `a in {1,2}` have the same diagnostic
channel

```text
P_theta(X=theta) = 1-epsilon,
P_theta(X=-theta) = epsilon,
0 < epsilon < 1/2.
```

Each diagnostic observation has positive KL

```text
K = (1-2 epsilon) log((1-epsilon)/epsilon).
```

The paired correction is deterministic:

```text
Z_1 = 1,
Z_2 = 0.
```

For action-1 fraction `p`, declare the scalar least-squares reader

```text
F(w;p) = 0.5 * {p(w-1)^2 + (1-p)w^2}.
```

Its Hessian is one and its unique minimizer is `w(p)=p`. Use deployment risk

```text
G(w) = w^2(1-w)^2
```

and threshold

```text
a = 1/D,  D >= 3,
rho = a^2(1-a)^2.
```

The exactly reader-safe allocation set is

```text
C_D = [0,1/D] union [1-1/D,1].
```

All records are atomic and append-only. A release must be delta-correct and
have its full retained allocation in `C_D`.

## 2. Two retained ledgers

Before the added record, retain one action-2 response:

```text
c_minus = (0,1).
```

After adding one action-1 response:

```text
c_plus = (1,1).
```

The added response has exactly the same diagnostic law and KL as the existing
record. Its diagnostic field is retained and used by the identifier. Its
paired correction moves the reader allocation from `0` to `1/2`.

## 3. Pre-record valid sequential policy

Starting from `c_minus`, continue querying action 2 only. Include the retained
diagnostic observation in the log-likelihood ratio and stop when the random
walk first reaches either `+m kappa` or `-m kappa`, where

```text
kappa = log((1-epsilon)/epsilon)
```

and `m>=2` is an integer. Release the sign of the crossed boundary.

Because only action 2 is used, the reader fraction remains zero at every time,
so release is pathwise reader-safe. The exact wrong-boundary probability under
either environment is

```text
delta_m = r^m / (1+r^m),
r = epsilon/(1-epsilon).
```

The expected number of total diagnostic records from lattice state zero is the
standard gambler's-ruin hitting time

```text
E_0 tau_m
  = {m/(p-q)} * {(1-r^m)/(1+r^m)},
p=1-epsilon, q=epsilon.
```

One record is already retained, hence this valid policy has exact expected
additional queries

```text
U_minus(epsilon,m)
  = {m/(1-2 epsilon)}
    * {(1-r^m)/(1+r^m)}
    - 1.
```

Therefore the optimal expected additional-query value `V_delta(c_minus)` is
at most `U_minus`.

## 4. Post-record universal lower bound

Starting from `c_plus=(1,1)`, after `s` added records the smallest attainable
action-1 fraction is `1/(2+s)` and the largest is `(1+s)/(2+s)`. Entering
either component of `C_D` requires

```text
s >= D-2.
```

This is pathwise and independent of diagnostic outcomes, action adaptation, or
the stopping statistic. Consequently every exactly reader-safe release policy
obeys

```text
V_delta(c_plus) >= D-2.
```

A finite valid policy exists: add action-1 records until the right component is
entered, then continue action 1 until the same likelihood boundary is crossed.
The right component remains invariant under further action-1 additions.

## 5. Stochastic antimonotonicity theorem

For every `epsilon in (0,1/2)` and integer `m>=2`, choose an integer

```text
D > 2 + U_minus(epsilon,m).
```

At confidence level `delta_m`, the fixed mandatory-reuse problem above
satisfies

```text
V_delta_m(c_plus)
  >= D-2
  > U_minus(epsilon,m)
  >= V_delta_m(c_minus).
```

Thus one additional trusted record with the same positive diagnostic
information as every other record strictly increases the optimal expected
number of future queries to an exactly reader-safe fixed-confidence release.

The comparison is unconditional over retained diagnostic outcomes. The
post-record lower bound holds for every outcome path; the pre-record value is
bounded by one explicit valid policy whose expectation includes the retained
sample.

## 6. Frozen numerical instance

Use

```text
epsilon = 0.05
m = 2
D = 6
a = 1/6
rho = 25/1296
```

Then

```text
kappa = log(19)
K = 0.9 log(19)
delta_2 = 1/362 = 0.0027624309 < 0.05
U_minus = 1.2099447514
D-2 = 4
post/pre lower ratio = 3.3059360731
strict gap = 2.7900552486
```

The claim uses the exact `delta_2` guarantee and may also be described as at
least 95% confidence.

## 7. Scope

- The theorem is existential and fixed-confidence.
- Safety is exact at release; a high-probability relaxation would need a
  separate expectation bound.
- The family varies `D` with the requested confidence boundary; the frozen
  numerical instance fixes one reader, threshold, and confidence level.
- The result compares the optimal post-record value to an explicit valid
  pre-record upper bound. It does not solve the general completion problem.
- The paired corrections are deterministic only to isolate the mechanism.
- No practical prevalence or external-data claim is made.

