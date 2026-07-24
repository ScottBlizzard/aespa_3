# N68 Finite-Terminal Viable Information

Date: 2026-07-16

Status: `PASS_N68_FINITE_ATTAINABILITY; NOVELTY_SCOPED_BY_EXACT_DESIGN_LITERATURE`

## Setup

Consider two environments `m in {0,1}` and a finite action set. At time `t`,
the predictable action `A_t` returns one complete atomic record `(X_t,Z_t)`.
The diagnostic field `X_t` has environment-dependent action law, while the
bounded correction field `Z_t` is deterministic conditional on the action.
Every `Z_t` is reused by a predeclared empirical reader.

For a finite stopping time `tau`, write

```text
q_tau = (N_1(tau),...,N_K(tau))/tau.
```

Every coordinate of `q_tau` is rational. Let `Delta_Q` be the rational points
of the simplex, let `R(q)` be the exact terminal deployment risk of the reader,
and define

```text
Q(rho)     = {q : R(q) <= rho},
Q_fin(rho) = closure(Q(rho) intersection Delta_Q).
```

For the two environments, let

```text
d_a   = KL(P_0^a || P_1^a),
d(q)  = sum_a q_a d_a,
I_pop = sup_{q in Q(rho)} d(q),
I_fin = sup_{q in Q_fin(rho)} d(q).
```

## Theorem N68.1 (finite-terminal characteristic time)

Assume bounded diagnostic log-likelihood ratios, deterministic bounded
correction responses, and an almost-surely finite policy that is
`delta`-correct in both environments and satisfies `R(q_tau)<=rho` pathwise.
Then

```text
E_0[tau] >= kl(1-delta,delta) / I_fin.
```

If safe rational allocations with information converging to `I_fin` exist,
there is a block likelihood-ratio test with

```text
P_m(error) <= exp(-L),
lim_{L to infinity} E_m[tau_L]/L = 1/I_fin,
R(q_{tau_L}) <= rho pathwise.
```

Hence `1/I_fin`, rather than `1/I_pop`, is the exact asymptotic
fixed-confidence characteristic time.

### Lower-bound proof

Let `D` be the terminal declaration. Data processing and `delta`-correctness
give

```text
kl(1-delta,delta)
  <= KL(P_0^{stopped transcript} || P_1^{stopped transcript}).
```

Predictable action selection and the chain rule give

```text
KL(stopped transcripts)
  = E_0[sum_{t<=tau} d_{A_t}]
  = E_0[tau d(q_tau)].
```

Pathwise terminal safety and finite counts imply
`q_tau in Q(rho) intersection Delta_Q`, so `d(q_tau)<=I_fin` on every
trajectory. Therefore the stopped KL is at most `I_fin E_0[tau]`.
No limiting action-frequency assumption is used.

### Matching upper-bound proof

Choose safe rational `q_L` with `d(q_L)->I_fin`, denominator `b_L=o(L)`, and
repeat a block containing exactly `b_L q_{L,a}` copies of every action. Inspect
the two-sided likelihood ratio only after complete blocks and stop when its
absolute value reaches `L`.

At every stopping checkpoint, cumulative action frequency equals `q_L`, so
the terminal reader is pathwise safe. Ville's inequality gives error at most
`exp(-L)`. The expected log-likelihood gain per block is `b_L d(q_L)`; bounded
overshoot is `O(b_L)=o(L)`. The renewal argument gives
`E[tau_L]/L -> 1/I_fin`. A diagonal choice of the rational sequence makes its
denominator lower order than `L`.

## Proposition N68.2 (strict bounded ridge gap)

Reuse the deterministic ridge responses from Proposition N65.16. If `q` is
the first-action fraction, the exact deployment risk is

```text
R(q) = 100(40000q^4 - 80000q^3 + 39865q^2 + 138q + 5)
       / (1600q^2 - 1660q - 101)^2.
```

Its derivative has the sign-determining factor

```text
(25q-11)(96000q^3 + 260800q^2 - 356800q + 121).
```

The left local minimizer is

```text
q_iso = 0.000339209675534...,
rho   = R(q_iso) = 0.048971239155318....
```

Modulo 17, the stationary cubic is

```text
q^3 + 3q^2 + 13q + 2,
```

which has no root in `F_17`. A cubic without a root is irreducible, so
`q_iso` is irrational. The viable set has the exact topology

```text
Q(rho) = {q_iso} union [q_c,1],
q_c = 0.987328311150247....
```

Thus the isolated point is population-viable but cannot equal any finite
action-count frequency, while rational points are dense in the right
component:

```text
Q_fin(rho) = [q_c,1].
```

Give action 1 a symmetric Bernoulli diagnostic error `0.20` and action 2 error
`0.05`. Their KL values are `0.831776617` and `2.649995081`, respectively, so
information decreases with `q`. Consequently,

```text
I_pop = d(q_iso) = 2.649378324,
I_fin = d(q_c)   = 0.854816515,
I_pop/I_fin      = 3.099353225.
```

The naive population rate is therefore impossible for every finite safe
stopped experiment in this bounded complete-record family.

## Collision Correction

Kiefer's exact-design formulation already distinguishes finite integer
replication counts from continuous approximate-design weights. Pukelsheim and
Rieder give efficient rounding and show ordinary efficiency loss decays as
`O(1/n)` or `O(1/n^2)` under differentiability; Filova and Harman develop
integer optimization for exact designs. Therefore the rational-frequency fact,
the terminology "exact design," and approximate-to-exact rounding are borrowed
and must be cited.

The strict N68 gap survives because its feasible set violates the density
condition behind vanishing rounding loss: the continuous optimum is an
isolated irrational feasible point, while every nearby exact design is unsafe.
The reader-induced ridge geometry supplies this failure mode, but the witness
is a sharp boundary counterexample rather than a broad algorithmic novelty.

Das and Basu further establish constraint-adaptive stopping and asymptotically
optimal pure exploration under unknown linear constraints. Thus a future
general algorithm must contribute more than estimating a feasible set and
tracking its optimizer; it must handle the reader-induced nonconvex topology
and complete-record transitions between disconnected components.

## Why This Is Not Track-and-Stop Novelty

The stopping martingale and block allocation are standard. The new object is
the strict failure of continuous-design rounding inside this reader-induced
nonconvex safety set. The block-SPRT, integer allocation, and likelihood-ratio
analysis are not claimed as new.

## Regular Cases

If `Q(rho)` is the closure of its rational points, then `Q_fin=Q` and the
correction vanishes. This includes any viable interval or polytope with
nonempty relative interior. In particular, the paper's paired linear family
has a rationally dense viable interval, so Theorem N65.8 remains unchanged.

The strict witness is intentionally a boundary counterexample. It shows that
a general theorem must either optimize over `Q_fin` or assume rational density,
interior approachability, or an equivalent regularity condition.

## Executable Contract

```text
src/finite_attainability.py
src/test_finite_attainability.py
scripts/run_n68_finite_attainability_gate.py
analysis/n68_finite_attainability_preregister_20260716.md
```

The locked run reports `PASS_N68_FINITE_ATTAINABILITY`: all nine gates pass,
the characteristic-time ratio is `3.099353`, and at `L=100000` the safe block
test has `E[tau]/L=1.171512` versus `1/I(q)=1.169975`.
