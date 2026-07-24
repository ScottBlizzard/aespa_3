# N65 Viability-Restricted Characteristic Time

Date: 2026-07-16

Decision: `PASS_MATCHING_TWO_ENVIRONMENT_RATE_WITH_SCOPE`

## Scope

This note closes the repeated-query part of G4 for a symmetric two-environment
family and an intercept correction reader. It proves a sequential
fixed-confidence lower bound, gives a matching test-then-complete construction,
and supplies a finite-sample reader certificate. It does not claim that the
resulting linear program, Chernoff testing, or cost-aware controlled sensing is
new. Those components are established literature.

The candidate contribution is the source of the constraint: the same joint
response that supplies identification information is irrevocably inserted into
the terminal reader. Its correction field creates an endogenous, reader-defined
cost even though the query has no externally assigned sensing cost.

## Joint response family

The environment is `theta in {-1,+1}`. Informative channel `j` returns a noisy
sign `X` with

```text
P_theta(X=theta) = 1-delta_j,   0<delta_j<1/2.
```

There are two channels:

```text
high information: delta_h < delta_l, correction field Z_h = -X;
low information:  delta_l,           correction field Z_l =  X.
```

Each informative query earns one unit of discovery. A completion query is
chosen after identification, earns no discovery, carries no environment
information, and has correction label equal to the declared sign. Every `Z` is
forced into the intercept reader

```text
A(H_B) = (1/B) sum_{t=1}^B Z_t,
R_theta(H_B) = (A(H_B)-theta)^2.
```

On the correct-declaration event, define the channel contamination radii

```text
d_h = 2(1-delta_h),
d_l = 2 delta_l.
```

If the asymptotic total-budget fractions are `(q_h,q_l,q_c)`, the reader's
population target shortfall is

```text
b(q) = d_h q_h + d_l q_l,
q_h + q_l + q_c = 1.
```

Thus a necessary and asymptotically sufficient reader constraint is

```text
Q_rho = {q_h,q_l >= 0:
         q_h+q_l <= 1,
         d_h q_h+d_l q_l <= sqrt(rho)}.
```

## Theorem N65.8 (viability-restricted characteristic time)

Let

```text
K_j = KL(P_+^j || P_-^j)
    = (1-2 delta_j) log((1-delta_j)/delta_j)
```

and define

```text
I_ord  = max(K_h,K_l) = K_h,
I_viab(rho) = max_{q in Q_rho} q_h K_h + q_l K_l.
```

Consider any nonanticipating forced-reuse policy that stops and declares an
environment almost surely under both hypotheses. No convergence or uniform
integrability of its action fractions is assumed. Require identification error
at most `delta` under both environments and terminal reader risk at most `rho`
with probability `1-eta_delta`, where `eta_delta -> 0`. Then

```text
liminf_{delta -> 0}
E_theta[tau_delta] / log(1/delta)
>= 1 / I_viab(rho).
```

For every interior allocation approaching an optimizer of `I_viab`, an i.i.d.
mixture sequential likelihood-ratio test followed by reader-aligned completion
queries satisfies

```text
limsup_{delta -> 0}
E_theta[tau_delta] / log(1/delta)
<= 1 / I_viab(rho).
```

Hence `1/I_viab` is the exact characteristic time for this family. Whenever
`0<I_viab<I_ord`, forced reuse creates a strict multiplicative identification
tax in addition to consuming labels that could have earned discovery.

### Lower-bound proof without a regular-policy assumption

Fix an environment `theta`, write `L=log(1/delta)`, and let

```text
Lambda_n = log(d P_theta / d P_{-theta})(H_n)
```

be the likelihood ratio of the complete adaptive transcript. Actions are
predictable, so policy probabilities cancel in the likelihood ratio. If action
`j` is informative, its increment is

```text
xi_t = theta X_t a_j,
a_j = log((1-delta_j)/delta_j),
E_theta[xi_t | H_{t-1}, A_t=j] = K_j.
```

Completion increments are zero. Thus

```text
M_n^Lambda = Lambda_n - sum_{t<=n} K_{A_t}
```

is a martingale with increments bounded in absolute value by
`2 a_max`, where `a_max=max_j a_j`.

Define an oracle correction label that equals the observed correction field on
informative actions and equals `theta` on completion actions. Set

```text
Y_t = 1-theta Z_t^oracle,
E_theta[Y_t | H_{t-1}, A_t=h] = d_h,
E_theta[Y_t | H_{t-1}, A_t=l] = d_l,
E_theta[Y_t | H_{t-1}, A_t=c] = 0.
```

Every `Y_t` lies in `{0,2}`, so

```text
M_n^Y = sum_{t<=n} (Y_t-d_{A_t})
```

is a martingale with increments bounded by `2`. On the correct-declaration
event the oracle and actual completion labels coincide. Moreover, all aligned
shortfalls are nonnegative, and terminal reader safety is exactly

```text
(1/tau) sum_{t<=tau} Y_t <= sqrt(rho).
```

The next step avoids optional-stopping and expectation-interchange arguments.
Let `D_theta` be the event that the policy declares `theta`. For any
`gamma in (0,1)`, stopped-transcript change of measure gives

```text
P_theta(D_theta and Lambda_tau < (1-gamma)L)
<= delta^gamma.
```

Indeed, on this event `exp(-Lambda_tau)>delta^(1-gamma)`, while
`P_{-theta}(D_theta)<=delta`. This identity only needs an almost-surely finite
stopped transcript; it does not invoke Wald's expected-sample identity.

For a martingale with increments bounded by `c`, Azuma's inequality and a
union bound over all `n>=n_0` give

```text
P(exists n>=n_0: |M_n|>=epsilon n)
<= 2 exp[-epsilon^2 n_0/(2c^2)]
   / {1-exp[-epsilon^2/(2c^2)]}.
```

Intersect correct declaration, reader safety, the likelihood floor, and the
two time-uniform martingale events. Its probability is at least

```text
1-delta-eta_delta-delta^gamma-r_Y(epsilon,n_0)-r_L(epsilon,n_0).
```

If `n_0 < (1-gamma)L/a_max`, the likelihood floor itself forces `tau>n_0`.
The reader martingale then yields the empirical, not limiting, constraint

```text
d_h N_h/tau+d_l N_l/tau <= sqrt(rho)+epsilon.
```

The likelihood martingale and the definition of the enlarged viable rate give

```text
(1-gamma)L
<= Lambda_tau
<= N_h K_h+N_l K_l+epsilon tau
<= tau {I_viab((sqrt(rho)+epsilon)^2)+epsilon}.
```

This is a pathwise budget lower bound on an event whose probability tends to
one. Choose

```text
gamma_L=epsilon_L=L^(-1/8),
n_0(L)=ceil(L^(3/4)).
```

Then `n_0=o(L)`, both geometric Azuma tails vanish because
`epsilon_L^2 n_0=L^(1/2)`, and continuity of the two-variable linear program
implies

```text
I_viab((sqrt(rho)+epsilon_L)^2) -> I_viab(rho).
```

Taking expectations proves the stated `liminf`. The executable finite form of
every term is in `src/stopped_viability_bounds.py`. The proof therefore covers
all almost-surely terminating adaptive policies in this family; the previous
regular-policy condition is removed rather than hidden in an appendix.

### Matching construction

Fix `(q_h,q_l,q_c)` strictly inside `Q_rho`, with
`q_I=q_h+q_l>0`. During identification, draw informative actions independently
with probabilities `(q_h/q_I,q_l/q_I)`. Let `S_n` be the log likelihood ratio
for `theta=+1` against `theta=-1`, set `b_delta=log(1/delta)`, and stop at

```text
T_delta = inf{n: |S_n| >= b_delta}.
```

Declare the boundary sign. After declaration, set

```text
tau_delta = ceil(T_delta/q_I)
```

and append `tau_delta-T_delta` reader-aligned completions.

### Lemma N65.8b (finite expected-time sandwich)

Under the true environment, the informative likelihood increments `W_t` are
i.i.d., bounded by `a_max`, and have positive drift

```text
mu_I = E_theta[W_t]
     = (q_h K_h+q_l K_l)/q_I.
```

The likelihood-ratio martingale and Ville's inequality give

```text
P_theta(wrong boundary) <= exp(-b_delta)=delta.
```

The stopping time has finite mean: for each fixed boundary, a finite block of
positive increments crosses the upper boundary with positive probability, so
blocking gives a geometric tail. Bounded increments and finite mean therefore
justify Wald's first identity

```text
E_theta[S_T] = mu_I E_theta[T_delta].
```

At stopping, a correct upper crossing lies in `[b_delta,b_delta+a_max]`
and a wrong lower crossing lies in
`[-b_delta-a_max,-b_delta]`. Consequently,

```text
{b_delta(1-2delta)-a_max delta}/mu_I
<= E_theta[T_delta]
<= {b_delta+a_max}/mu_I.
```

Dividing by `b_delta` proves

```text
E_theta[T_delta]/b_delta -> 1/mu_I.
```

Completion rounding contributes less than one total label, so

```text
E_theta[tau_delta]/b_delta
-> 1/(q_h K_h+q_l K_l).
```

This argument proves mean convergence directly; no unproved uniform
integrability or generic renewal citation is needed.

For reader safety at an optimizer on the boundary, choose one strictly feasible
anchor `q^0`, an optimizer `q*`, and the explicit diagonal mixture

```text
s_delta = b_delta^(-1/4),
q^delta = (1-s_delta)q* + s_delta q^0.
```

Its information rate converges to `I_viab`, while its population reader slack
is order `s_delta`. Since `T_delta>=b_delta/a_max` deterministically, the same
time-uniform Azuma bound used in the lower proof makes the probability of a
reader deviation larger than half this slack at most

```text
O(exp[-c s_delta^2 b_delta])
= O(exp[-c sqrt(b_delta)]) -> 0.
```

Action-frequency deviations obey the same bound. The wrong-declaration event
has probability at most `delta`; hence terminal reader safety tends to one.
Applying Lemma N65.8b to the triangular sequence `q^delta`, whose bounded drift
converges to the positive optimal drift, proves the stated `limsup`.

## Corollary N65.8a (natural paired trajectory with no completions)

The strict characteristic-time tax does not require a policy-written completion
label. Let an informative action `j in {h,l}` return one bounded paired scalar
trajectory

```text
Y_j(0)=X_j,
Y_j(s_j)=(1+s_j)X_j,
Z_j=Y_j(s_j)-Y_j(0)=s_j X_j,
s_h=-1, s_l=+1,
P_theta(X_j=theta)=1-delta_j.
```

The baseline field `X_j` supplies environment information and the paired effect
`Z_j` is forced into the intercept reader. Both are derived from the same atomic
record. Every action is informative and there is no completion action, so

```text
q_h+q_l=1,
d_h q_h+d_l q_l <= sqrt(rho).
```

The lower proof above applies after deleting the completion action. An i.i.d.
mixture likelihood-ratio test gives the matching upper rate. For

```text
delta_h=0.05, delta_l=0.20, rho=0.25,
```

the optimizer is

```text
q_h=1/15, q_l=14/15,
I_viab^pair=0.9530,
I_ord=2.6500,
I_ord/I_viab^pair=2.78.
```

Thus all labels continue to earn diagnostic information, yet complete paired-
response reuse imposes a strict `2.78x` asymptotic identification-time tax. To
obtain terminal safety with probability tending to one, the matching policy
approaches the boundary from allocations with vanishing reader slack slower
than the `tau^(-1/2)` reader fluctuation scale.

## Fixed-horizon corollary

For a phase-separated fixed-count design, replace `K_j` by the binary Chernoff
information

```text
C_j = -log(2 sqrt(delta_j(1-delta_j))).
```

The best viable exponent within this design class is

```text
C_viab(rho) = max_{q in Q_rho} q_h C_h + q_l C_l.
```

This is not stated as a global optimum over every outcome-adaptive constrained
controller. The sequential KL theorem above is the adaptive fixed-confidence
claim; the Chernoff expression is used for the executable fixed-budget audit.

## Proposition N65.9 (finite reader certificate)

Fix integer counts `(n_h,n_l,n_c)` summing to `B`, and let `n=n_h+n_l`. On the
correct-declaration event, set

```text
b_B = (d_h n_h+d_l n_l)/B,
s_B(eta) = sqrt(2 n log(2/eta))/B.
```

Let `R_theta^oracle` denote the reader risk if completion labels use the true
sign. Hoeffding's inequality for bounded correction labels gives

```text
P(R_theta^oracle(H_B)>rho) <= eta
```

whenever

```text
b_B + s_B(eta) <= sqrt(rho).
```

Enumerating all integer count pairs and maximizing information under this
one-sided certificate costs `O(B^2)`. The certificate is computable before any
test outcome is used; only the completion sign depends on the likelihood-ratio
decision. If identification error is at most `delta`, a union bound gives joint
identification-and-reader success at least `1-delta-eta`. A conditional reader
failure claim of `eta` is not made because conditioning on a correct likelihood
decision changes the diagnostic-label distribution.

## Verified strict gap

For

```text
delta_h=0.05, delta_l=0.20, rho=0.10,
```

the exact optimizer uses

```text
q_h=0, q_l=0.7906, q_c=0.2094.
```

The high-information channel is rejected because it has lower information per
unit of reader contamination. The resulting rates are:

| Regime | Viable rate | Ordinary rate | Characteristic-time inflation |
|---|---:|---:|---:|
| Sequential KL | 0.6576 | 2.6500 | 4.03x |
| Fixed-horizon Chernoff | 0.1764 | 0.8304 | 4.71x |

Exact binomial enumeration at budgets `20,40,80,160,320` verifies the finite
certificate. The high-only policy reaches essentially perfect identification
while its joint identification-and-reader success is zero. The certified policy
reaches joint success `0.9994` at `B=320` with reader-risk upper bound `0.0994`.

## Collision accounting

Naghshvar and Javidi already establish active sequential hypothesis-testing
information rates and asymptotically optimal policies. Nitinawarat and
Veeravalli already handle controlled sensing with non-uniform action costs and
decision-risk constraints. Therefore none of the following is available as a
novelty claim:

- maximizing KL or Chernoff information over action proportions;
- adding an exogenous linear sensing-cost constraint;
- a test-then-complete decomposition by itself; or
- asymptotic likelihood-ratio tracking.

The residual statement is narrower and more specific: forcing each joint audit
response into a declared downstream learner induces a terminal, learner-defined
feasibility region; this can make a strictly more informative response unusable
and inflate the exact identification characteristic time. In the intercept
family this region reduces to a linear cost. For general learned readers it is
history-dependent and non-additive, which remains the open high-ceiling problem.

## Proposition N65.11 (reader complementarity is not a scalar action cost)

The reader-induced feasible family need not reduce to the linear-cost instance
above. Consider two query channels with the same finite-KL diagnostic kernel.
Their correction labels are deterministic opposites, `Z_+=+1` and `Z_-=-1`.
The declared reader minimizes

```text
(1/(2B)) sum_t (w-Z_t)^2 + (lambda/2)w^2,
```

and deployment target is zero. For query fractions `(q_+,q_-)` summing to one,

```text
w(q) = (q_+-q_-)/(1+lambda),
R(q) = (q_+-q_-)^2/(1+lambda)^2.
```

Fix `0<=rho<1/(1+lambda)^2`. Each pure allocation is unsafe, while the 50/50
allocation has zero risk. No scalar per-action cost budget

```text
c_+ q_+ + c_- q_- <= C
```

can represent these three feasibility judgments: rejecting both pure
allocations requires `c_+>C` and `c_->C`, which also rejects their midpoint.
Because both channels have the same information and every query remains
informative, the balanced policy attains the full ordinary information rate.

Thus action-wise safety filtering can abstain even when a fully informative
terminal-safe sequence exists. The result rules out a direct reduction to one
nonnegative scalar sensing cost; it does not claim that arbitrary convexly
constrained experimental design is new. Hsu and Wang already characterize
active-testing error-exponent regions under families of expected selection
budget constraints. The residual distinction is that the feasible region here
is generated by fitting the declared reader to the same responses and can
contain cancellation between individually unsafe actions.

## Gate consequence

G4 is now `PASS_MATCHING_TWO_ENVIRONMENT_RATE_WITH_SCOPE`, and Proposition
N65.11 closes the immediate objection that every result is merely a scalar
cost-aware sensing reduction. The original CARA method route is still blocked
because the retrospective query-time shift certificate accepts zero cells. The
supported route is a DUAL-ID theory paper centered on forced-reuse tax, viable
information, and reader-induced complementarity, with any practical general
reader algorithm left outside the main claim until a nonvacuous certificate is
proved.
