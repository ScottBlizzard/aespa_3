# N69 Component-Persistent Reader Stopping

Date: 2026-07-16

Status: `NOVELTY_AUDITED; N69_PART_B_PASS; N70_PHASE_CHECK_PASS`

## Structural Problem

In ordinary single-answer pure exploration, the information objective is
concave in the sampling weights and the domain is the convex simplex. The set
of oracle weights for one answer is therefore convex. C-tracking may average
valid oracle outputs without leaving that set.

A mandatory fitted reader changes the domain to `Q_m(rho)`, which can be
nonconvex. Even with one correct declaration, the constrained oracle set can
have disconnected components. Averaging two valid oracle allocations can then
be reader-unsafe. Degenne--Koolen stickiness is indexed by multiple correct
answers; it does not by itself select a component when the answer is unique.

## Proposition N69.1 (single-answer oracle averaging can be unsafe)

Use the bounded ridge reader from Proposition N65.16 at threshold `rho=0.1`.
Its viable set is

```text
Q(rho) = [0, 0.0149870235...] union [0.9720403354..., 1].
```

Give both actions the same symmetric Bernoulli diagnostic channel with error
`0.05`. The information rate is the constant `2.649995081` for every mixture,
so both pure allocations are valid global oracle weights for the unique binary
declaration problem. Nevertheless,

```text
R(0)   = 0.049015 < 0.1,
R(1)   = 0.030863 < 0.1,
R(1/2) = 0.900922 > 0.1.
```

An oracle sequence alternating between `0` and `1`, followed by cumulative
tracking, converges to `1/2` and violates terminal reader safety. Fixing either
viable component preserves exactly the same diagnostic rate and is safe. This
is a failure of oracle averaging in a single-answer problem, not a new claim
about C-tracking on its standard convex domain. N69's fixed starting phase
failed one nuisance balance gate at the odd `L=30` boundary; the independently
seeded, preregistered N70 phase-balanced check passed all seven gates and still
had zero safe averaged-oracle releases at every boundary.

## Algorithm N69.2 (component-persistent block-SPRT)

Consider two simple environments, finitely many actions, bounded diagnostic
log-likelihood ratios, and bounded correction responses consumed by a
predeclared strongly convex empirical reader. The terminal deployment risk of
the fitted reader is directly evaluable from the complete record. For each
environment `m`, assume an offline global oracle provides a sequence of safe
rational block allocations `q_{m,L}` satisfying:

1. `q_{m,L}` lies in one fixed, labelled viable component;
2. its population reader risk is at most `rho-gamma_L`;
3. `gamma_L` dominates reader estimation error and tends to zero;
4. its block denominator is `b_L=o(L)`; and
5. its information tends to the finitely attainable optimum `I_m^fin`.

If several components attain the optimum, use one fixed total order on
component labels. At each complete block boundary:

```text
1. set m_hat to the likelihood maximizer;
2. execute one entire q_{m_hat,L} block;
3. update the full-record reader without deleting earlier blocks;
4. stop only if the identification GLR crosses L
   and the terminal reader risk is at most rho.
```

The component label is attached to an environment-level oracle, not selected
afresh from an arbitrary set-valued optimizer. A transition between components
may pass through unsafe cumulative mixtures; this is allowed because safety is
required at release, but stopping is disabled during that transition.

## Theorem N69.3 (conditional achievability and release safety)

Assume additionally that every candidate block has positive KL drift under
both environments and that the likelihood MLE has a uniformly integrable
last-exit time. Let the reader population map be locally Lipschitz at each
target block and let the empirical reader obey an exponential deviation bound
along eventually fixed block schedules. It is sufficient to choose margins and
block denominators such that

```text
gamma_L -> 0,
sqrt(L / log L) gamma_L -> infinity,
b_L / (L gamma_L) -> 0.
```

These conditions make both pre-stabilization contamination and reader
estimation error smaller than the population margin in expected first-order
time. Then Algorithm N69.2 obeys

```text
P_m(wrong declaration) <= exp(-L),
R_m(w_hat_tau) <= rho pathwise,
P_m(tau < infinity) = 1,
limsup_{L to infinity} E_m[tau]/L <= 1/I_m^fin.
```

Here the second display is conditional on the deployment risk being directly
evaluable from the retained record. It is not a certificate for an unknown
deployment distribution.

### Correctness

The likelihood-ratio martingale is unchanged by predictable block selection.
Inspecting it at fewer times cannot increase the Ville boundary-crossing
probability, so the wrong boundary probability is at most `exp(-L)`.

### Reader safety

Safety is a release condition evaluated on the full retained record. It is
therefore pathwise by construction, including after a component transition.
This theorem assumes the declared deployment risk is evaluable; an estimated
deployment distribution would require a separate anytime-valid upper
certificate.

### Almost-sure stopping

Positive KL under each candidate block makes the likelihood MLE eventually
equal the true environment. From that finite random time onward, all new
blocks use the fixed true component. Earlier complete records are retained but
their fraction vanishes. The cumulative action frequency and empirical reader
therefore converge to the strict interior target, so the reader gate eventually
stays open; positive diagnostic drift then crosses the correct boundary.

### First-order achievability

The expected pre-stabilization contamination is lower order relative to
`L gamma_L`, and the empirical reader error is smaller than `gamma_L` with a
summable tail. Thus the expected reader-guard delay is `o(L)`. After
stabilization, information per query tends to `I_m^fin`; bounded likelihood
increments and `b_L=o(L)` make overshoot lower order, yielding the displayed
limsup.

This does **not** automatically prove a matching lower bound for a stochastic
reader. The N68 stopped change-of-measure lower bound applies when terminal
reader risk is an exact function of finite action counts. Under that additional
condition, the limsup above and N68 give equality. Equality also holds in the
stochastic ridge instance below for a different reason: its component oracle
uses the ordinarily most informative action, so the unconstrained diagnostic
lower bound already equals `1/I_m^fin`.

## Stochastic Ridge Instance

The executable instance keeps the N65 ridge features and target means, then
adds independent bounded correction noise `+/-0.1`. Diagnostic Bernoulli laws
are

```text
                 action 1    action 2
environment 0       0.50        0.01
environment 1       0.99        0.50
```

Thus environment 0 prefers the right reader component and environment 1 the
left. One warm-up response per action is retained. The adaptive policy chooses
the component indexed by the current likelihood maximizer. `component_id_only`
releases at the first diagnostic boundary; `component_joint` also requires the
full-record ridge risk to pass; `oracle_joint` knows the true component and is
only a rate reference.

## Novelty Boundary

- Garivier--Kaufmann own C-tracking and GLR stopping.
- Degenne--Koolen own answer-sticky tracking for nonconvex oracle sets caused by
  multiple correct answers.
- Carlsson et al. own known linear constrained pure exploration.
- Das--Basu own unknown linear constraints and constraint-adaptive stopping.
- Kiefer and successors own exact integer design and rounding.

Poiani--Bernasconi--Celli further own finite-confidence analysis of Track-and-
Stop and Sticky Track-and-Stop, and Sticky-Sequence Track-and-Stop for infinite
answer spaces. Wan et al. own sequential decision-focused data collection and
stopping for a final downstream model. Batched BAI owns low-switch
identification, while feasible BAI owns separate performance/constraint tests.

The candidate contribution is therefore narrower: a fitted complete-record
reader can disconnect the oracle domain even when the declaration has one
answer, and old responses cannot be deleted during a component transition, so
release needs a direct reader guard. Component persistence is an adaptation of
stickiness, not a new generic tracking primitive or nonconvex optimizer.

## Formal Evidence Status

- N69 Part A: five substantive gates passed; one fixed-phase parity-balance
  gate failed and remains recorded as a formal failure.
- N69 Part B: all eight locked adaptive-component gates passed.
- N70: all seven independently seeded phase-balanced gates passed; this is a
  declared post-diagnostic robustness check, not an untouched confirmation.

## Executable Contract

```text
src/component_sticky_reader.py
src/test_component_sticky_reader.py
scripts/run_n69_component_persistent_reader.py
analysis/n69_component_persistent_preregister_20260716.md
```
