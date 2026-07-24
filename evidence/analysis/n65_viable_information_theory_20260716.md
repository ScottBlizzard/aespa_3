# N65 Finite-KL Viable-Information Theory

Date: 2026-07-16

Decision: `PASS_LOW_BUDGET_FINITE_KL_GAP`

## Objective

The deterministic N65.1 witness identifies its environment in one query and
therefore has infinite pairwise KL. This note constructs a noisy joint response
with finite positive KL. It proves that ordinary information can be unusable
under forced terminal reuse even when split use attains arbitrarily high target
confidence with the same two labels.

## Joint audit response

There are two environments with deployment target `theta in {-1,+1}`. A query
can expose multiple statistics of the same paired intervention response. The
diagnostic returns

```text
(X, Z, F),
```

where `X` is a failure-side statistic available to the query policy, `Z` is the
field consumed by the declared correction reader, and `F` is discovery credit.
This separation is operationally natural: one response trajectory produces a
failure decision, severity/context statistics, and a correction target.

For an error level `0<delta<1/2`, the diagnostic satisfies

```text
P_theta(X=theta) = 1-delta,
Z = 0,
F = 1.
```

There are sufficiently many positive and negative completion items. A
completion of sign `s` has correction label `Z=s`, no discovery credit, and no
environment information. The reader predicts the mean of every correction
label supplied to it. Deployment risk is squared error to `theta`.

## Proposition N65.6 (finite-KL coupling gap)

Fix `1/9 <= rho < 1/4` and `0<delta<1/2`. Then:

1. one unconstrained diagnostic query has finite positive information

```text
KL(P_+ || P_-)
  = (1-2 delta) log((1-delta)/delta) > 0;
```

2. at total budget two, split use reaches an acceptable terminal reader with
   probability `1-delta`;
3. at total budget two, every forced-reuse policy has success probability zero,
   even if it is given the true environment after the diagnostic;
4. at total budget three, forced reuse reaches success probability `1-delta`.

Hence ordinary information is positive while viability-restricted information
at budget two is zero, and the forced-use coupling costs one additional query.

### Proof

Under the positive environment, `X` is Bernoulli with success probability
`1-delta`; under the negative environment it is Bernoulli with success
probability `delta`. Expanding binary KL gives the stated finite expression.

The split policy queries the diagnostic, chooses completions with sign `X`, and
trains the reader only on the completion response. When `X=theta`, which occurs
with probability `1-delta`, reader risk is zero.

Any successful audit must query the diagnostic because it is the only item with
discovery credit. At budget two, even an oracle-chosen matched completion gives
forced reader prediction `theta/2` from labels `{0,theta}`. Its risk is `1/4`,
which exceeds `rho`; all mismatched completions are worse. Therefore no
forced-reuse terminal set can be acceptable.

At budget three, query the diagnostic and two distinct completions with sign
`X`. On correct identification, the reader predicts `2theta/3` and has risk
`1/9 <= rho`. On incorrect identification it fails, so success probability is
exactly `1-delta`.

## General budget law

With one zero-labeled diagnostic and `B-1` oracle-matched completions, the best
forced prediction is `(1-1/B)theta` and risk is `1/B^2`. Therefore

```text
B_forced^*(rho) = max(2, ceil(1/sqrt(rho))),
B_split^*(rho)  = 2,
Tax(rho)        = max(2, ceil(1/sqrt(rho))) - 2,
```

at identification confidence `1-delta`. The finite-KL signal changes the
confidence, not this conditional dilution law.

## Verified values

At `rho=0.2`, the generated gate reports:

| `delta` | Target confidence | Ordinary one-query KL | Viable information at B2 | Split B2 success | Forced B2 success | Forced B3 success |
|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 0.80 | 0.8318 | 0 | 0.80 | 0 | 0.80 |
| 0.10 | 0.90 | 1.7578 | 0 | 0.90 | 0 | 0.90 |
| 0.05 | 0.95 | 2.6500 | 0 | 0.95 | 0 | 0.95 |
| 0.01 | 0.99 | 4.5032 | 0 | 0.99 | 0 | 0.99 |

The exact formulas and boundary checks are implemented in
`src/viable_information_gap.py` and tested independently.

## Proposition N65.7 (feasible strict information gap)

The preceding instance has zero viable information because forced reuse is
globally infeasible at budget two. That is not necessary. Add two diagnostic
channels, each with discovery one and a finite-KL sign `X`:

```text
high-information channel: P(X=theta)=1-delta_h, Z=-X;
low-information channel:  P(X=theta)=1-delta_l, Z= X,

0 < delta_h < delta_l < 1/2.
```

Fix total budget two, reader-risk threshold `4/9<=rho<1`, and required
confidence `1-delta_l`. After either diagnostic, the second query chooses one
completion label from `{+1,-1}`.

The low-information policy chooses completion `X`. Its forced reader sees
`{X,X}`, predicts `X`, and succeeds with probability `1-delta_l`, so the
problem is feasible. For the high-information channel, choosing completion `X`
produces reader mean zero and risk one; choosing completion `-X` predicts
`-X` and succeeds only when the high-information sign was wrong, with
probability `delta_h`. Thus the high-information channel cannot meet the target
confidence.

Binary symmetric KL decreases strictly with the error probability on
`(0,1/2)`. Consequently,

```text
0 < KL(delta_l) = I_2^viable
  < KL(delta_h) = I_2^unconstrained.
```

At budget three, the high-information policy chooses two completions `X`. Its
reader predicts `X/3`, with risk `4/9` when `X=theta`, so it succeeds with
probability `1-delta_h`. One additional completion therefore restores the
otherwise preferred information channel.

For `delta_l=0.2` and `rho=0.5`, exact values are:

| `delta_h` | Target confidence | Ordinary information | Viable information | Ratio | High B2 success | Low B2 success | High B3 success |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 0.80 | 1.758 | 0.8318 | 2.11 | 0.10 | 0.80 | 0.90 |
| 0.05 | 0.80 | 2.650 | 0.8318 | 3.19 | 0.05 | 0.80 | 0.95 |
| 0.02 | 0.80 | 3.736 | 0.8318 | 4.49 | 0.02 | 0.80 | 0.98 |
| 0.01 | 0.80 | 4.503 | 0.8318 | 5.41 | 0.01 | 0.80 | 0.99 |

This closes the global-infeasibility weakness: the constrained problem is
solvable, but its optimal query is strictly less informative because the most
informative response is reader-incompatible at the available budget.

## Novelty accounting

This result is not a generic multiple-answer lower bound: it compares ordinary
identification information with information admissible under a learned terminal
reader. It is also not a novelty claim for commitment by itself. The new
candidate statement is that **an informative response may have positive finite
KL yet zero usable information at a fixed budget because forcing its correction
field into the terminal reader destroys all acceptable completions**.

Proposition N65.7 supplies the previously missing feasible instance with
several query channels: a high-information channel is terminal-incompatible, a
lower-information channel is viable, and the information values are finite and
strictly separated. The repeated-query extension is now proved in
`analysis/n65_characteristic_time_theory_20260716.md`: the
viability-restricted sequential KL characteristic time is finite, strictly
larger than the ordinary one, and matched by a scoped test-then-complete policy.

## Gate update

G4 advances to `PASS_MATCHING_TWO_ENVIRONMENT_RATE_WITH_SCOPE`. The
deterministic/infinite-KL, global-infeasibility, and repeated-query objections
are closed for the symmetric intercept-reader family. G5 fails as a practical
method gate because the locked retrospective shift certificate accepts zero of
76 cells. No prospective data are authorized.
