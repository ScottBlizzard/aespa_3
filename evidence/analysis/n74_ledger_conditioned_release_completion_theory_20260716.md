# N74 Ledger-Conditioned Release Completion Theory

Date: 2026-07-16

Status: `THEORY_FROZEN_BEFORE_FORMAL_SIMULATION`

## 1. Setup

Fix a true simple environment `theta` and `K` actions. Let
`d_theta,a = KL(P_theta,a || P_not-theta,a) > 0`, and define

```text
I_theta(p) = sum_a p_a d_theta,a.
```

The retained ledger contains `n` records with deterministic action allocation
`q`. No record may be deleted, downweighted, or reassigned. A supplied compact
reader-safe component is `C`. For `p in C`, let

```text
beta(q,p) = min_{a:q_a>0} p_a / q_a,
```

with `beta=0` when an old positive-mass action has zero terminal mass.

## 2. KL-Completion Envelope

Define the divisible-mass terminal size

```text
T_KL(n,q,C,L)
  = inf_{p in C, I_theta(p)>0}
      max{n / beta(q,p), L / I_theta(p)}
```

and the added-record completion cost

```text
A_KL(n,q,C,L) = T_KL(n,q,C,L) - n.
```

The two terms have different meanings:

- `n/beta(q,p)` is the smallest final ledger that can contain every old action
  count while ending at `p`;
- `L/I_theta(p)` is the terminal size needed for expected diagnostic information
  `L` at allocation `p`.

### Proposition 1: exact divisible-mass completion

For a deterministic information-budget design, `T_KL` is exactly the minimum
terminal mass that can both retain all old counts, end in `C`, and carry
diagnostic information at least `L`.

Proof. A terminal pair `(T,p)` is append-only feasible iff
`T p_a >= n q_a` for every action. This is equivalent to
`T >= n/beta(q,p)`. Its information is `T I_theta(p)`, so the evidence
constraint is equivalent to `T >= L/I_theta(p)`. For fixed `p`, the smallest
feasible `T` is the maximum of those two lower bounds; minimizing over `C`
gives the display. Conversely, at any feasible `(T,p)`, the residual counts
`T p - n q` are nonnegative and sum to `T-n`, so they define an append-only
continuation attaining the bound. QED.

### Proposition 2: candidate-conditioned stochastic lower bound

Suppose `C` is convex. Consider a one-sided candidate-confirmation rule with
finite expected terminal size `tau`, terminal allocation `q_tau in C` almost
surely, no deletion of the initial `nq` counts, and true-candidate log likelihood
at least `L` almost surely. Under the standard predictable-sampling Wald
identity,

```text
E_theta[tau] >= T_KL(n,q,C,L).
```

Proof. Let `p_bar = E[tau q_tau]/E[tau]`. Convexity gives `p_bar in C`.
Retained counts give `E[tau] p_bar,a >= n q_a`, hence
`E[tau] >= n/beta(q,p_bar)`. Wald's identity and the terminal likelihood
condition give `E[tau] I_theta(p_bar) >= L`. Taking the larger bound and then
the infimum over `C` proves the claim. QED.

This is a lower bound, not a general exact stochastic stopping-time identity.
Bounded-increment tracking toward an interior minimizer is expected to approach
it up to rounding, likelihood overshoot, and certificate delay; N74 tests that
statement empirically.

## 3. Completion-Aware Component Selection

For supplied convex components `C_1,...,C_J`, define

```text
j_KL(n,q,L) in argmin_j T_KL(n,q,C_j,L).
```

The selected component is cached per candidate environment. Caching is
essential: recomputing a different minimizer after every fluctuation can restore
the oracle-averaging failure that component persistence was designed to avoid.

Two one-dimensional selectors are nested special cases:

- debt-only: minimize `n/beta`, appropriate only when evidence is nonbinding;
- information-only: maximize `I_theta`, recovered as `L/n` becomes dominant.

Neither selector is uniformly correct at finite `n,L`.

## 4. Closed-Form Ridge Reversal

Let the first-action fraction be `p`, with reader-safe components

```text
C_left  = [0,a],
C_right = [b,1],
0 < a < b < 1.
```

Start at unsafe `q in (a,b)`. Under environment 1, let the first action have
information `d_0` and the second action `d_1>d_0`, so

```text
I(p) = d_1 - (d_1-d_0)p.
```

For the left component,

```text
p_left(L) = min{a, n q d_1 / [L + n q(d_1-d_0)]},
T_left(L) = max{n q/p_left(L), L/I(p_left(L))}.
```

For the right component, both feasibility and evidence worsen as `p` increases,
so

```text
T_right(L) = max{n(1-q)/(1-b), L/I(b)}.
```

For the frozen ridge geometry (`rho=0.1`), `n=100`, `q=0.95`, and the existing
environment-1 diagnostic channels:

```text
a = 0.01498702351307586
b = 0.9720403353534008
d_0 = 0.637145646205098
d_1 = 1.614463080360851
```

The exact crossover is

```text
L_cross = 4211.960818442361.
```

At `L=100`, information-only chooses the distant left component and requires
`6238.817` additions in the relaxation, whereas the nearby right component
requires `78.829`. At `L=12000`, debt-only still chooses right and requires
`17959.476` additions, whereas the high-information left component requires
`7390.320`. Thus the fastest asymptotic component is slower before the
crossover, and the nearest component is slower after it.

## 5. Algorithmic Interface

At the first stable visit to candidate `theta`:

1. enumerate supplied labelled safe components;
2. compute or upper-bound `T_KL(n,q,C,L)` for each;
3. cache one minimizer using a fixed deterministic tie rule;
4. track an append-only residual toward its minimizing allocation;
5. release only when the GLR, component-alignment, and ledger-certificate guards
   all pass.

This changes component choice, not correctness machinery. Ville controls wrong
identification; the supplied ledger certificate controls reader safety.

## 6. Scope

- Exactness is for the divisible deterministic KL-completion problem.
- Proposition 2 is a stochastic lower bound for convex selected components and
  a one-sided candidate-confirmation rule.
- The paper must not call `T_KL` an exact general expected stopping time.
- Component discovery, nonconvex optimization, and certificate construction
  remain supplied interfaces.
- The ridge experiment is a controlled witness of the predicted reversal, not
  a benchmark or prevalence claim.

