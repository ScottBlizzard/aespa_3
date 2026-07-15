# Project Primer for a Zero-Context Reviewer

## Start From Zero

Assume you have never seen this project, its paper, its internal experiment
IDs, or any previous conversation about it. Do not infer missing context from
names such as `N43`, `reader`, `reserve`, or `correction`. This document defines
the project vocabulary and scientific state needed to read the repository.

The `Nxx` labels are chronological internal experiment/decision IDs. They are
not dataset versions, theorem numbers, or names from the literature.

## The Problem in One Paragraph

A time-series forecaster is trained to predict an observational future from a
past context. In practice, users may edit one input variable in that context
and roll the same forecaster forward as if the edit represented an
intervention. The resulting trajectory implies a causal-looking claim such as
"if action `a` were applied, outcome `o` would change by this amount." Forecast
accuracy alone does not validate that claim. The true paired intervention
outcome is expensive, so an auditor can verify only `B` claims from a finite
pool. The same verified outcomes are often reused to calibrate or correct
future claims. The project asks whether selecting labels to discover as many
false claims as possible also produces good data for held-out correction.

## Formal Objects

Let `C = X_{1:t}` be an observed multivariate context and let a frozen
forecaster produce `M(C)`. Editing the context with action `a` gives `C^a` and
the interface returns `M(C^a)`. For outcome coordinate `o` and horizon `H`, the
model-implied mean intervention effect is

```text
tau_hat_i = H^{-1} sum_h [M(C_i^a)_{h,o} - M(C_i)_{h,o}].
```

A costly audit query reveals a paired intervention future and its true effect
`tau_i`. At the paper's fixed threshold `theta = 0.20` in normalized outcome
units, a claim is false if it is an unsupported large-effect claim, has the
wrong sign, or has material magnitude error

```text
|tau_hat_i - tau_i| > max(theta, 0.75 |tau_i|)
```

for a material true effect. Missed material effects are included.

For an audit pool `A`, let `f_i` be the hidden false-claim label revealed only
after querying item `i`. A selected set `S`, with `|S| = B`, has discovery
utility

```text
D(S) = sum_{i in S} f_i.
```

The same queried outcomes train a declared correction rule `g_S`. Its held-out
deployment risk is

```text
R_g(S) = E_{i ~ P}[loss(g_S(i), Y_i^{do(a_i)})].
```

The central question is whether one legal query policy can achieve high
`D(S)` while controlling `R_g(S)` under the same outcome-label budget.

## What "Discovery" and "Correction" Mean

- **Discovery** means counting false intervention claims among queried items.
  It is not population-risk estimation and it is not merely uncertainty
  sampling.
- **Correction** means using only the queried paired outcomes to improve a
  frozen, declared held-out readout of future intervention claims. It is an
  audit-data utility measurement, not end-to-end retraining of the forecaster.
- **Reader** means the correction model/readout trained on selected outcomes.
  It does not mean a human paper reader or reviewer.
- **Dual use** means that every costly paired outcome counts immediately as a
  discovery result and is also part of the outcome-label budget available for
  correction. Adding a second hidden label budget changes the problem.
- **Survey estimation** is a third objective. The paper does not infer
  population prevalence from either discovery or correction performance.

## Current Paper Identity

The current manuscript is a scoped principle/negative-result paper titled:

```text
Finding Failures Is Not Fixing Them:
The Discovery--Correction Conflict in Time-Series Intervention Audits
```

Its main claim is not that all search-selected sets are bad for every learner.
It claims that discovery and correction are distinct objectives, can separate
sharply for a named standard reader, and remain in all-budget empirical
conflict under the evaluated protocols. Two intuitive support constraints
preserve discovery gains but fail zero-retuning external correction control.

An internal strict review scored the frozen paper as follows. These are project
diagnostics, not official conference reviews:

| Dimension | Score / 10 | Current interpretation |
|---|---:|---|
| Novelty | 8.2 | The dual-use formulation plus standard-reader separation is strong; global priority remains bounded by literature search |
| Significance | 8.3 | The warning matters for action-facing forecasting and adaptive auditing |
| Technical soundness | 8.9 | Exact proofs, executable tests, preregistered gates, and explicit scope |
| Empirical evidence | 8.8 | Strong within controlled/EpiCF scope; no real acquisition-ranking confirmation |
| Algorithmic contribution | 5.8 | No successful portable acquisition method survived |
| Writing and figures | 8.6 | Coherent seven-page body after the N64 flow edit |
| Reproducibility | 9.3 | Logged choices, validators, fixed selections, and 174 passing tests |

The purpose of this handoff is to determine whether the 5.8 algorithmic score
can be raised by a genuinely new method or by a deeper impossibility/abstention
result. Cosmetic modules do not solve the problem.

## Current Theory

### Proposition 1: standard-ridge arbitrary separation

For every budget `B`, desired gap `G`, and fixed ridge parameter, the paper
constructs a finite `2B`-item audit problem. The `B` false claims are the unique
discovery optimum but provide no deployment-relevant feature directions. A
same-budget representative set spans those directions and has zero correction
risk. By increasing the target magnitude, the ridge-risk gap becomes
arbitrarily large.

This is a worst-case construction for a standard ridge reader. It is not a
learner-independent impossibility theorem.

### N62: restricted reader-aware alignment

For a well-specified no-intercept ridge class, the exact deployment risk is

```text
R_lambda(S) = lambda^2 theta^T (A_S + lambda I)^{-1}
              Sigma (A_S + lambda I)^{-1} theta,
```

where `A_S = X_S^T X_S` and `Sigma` is the deployment second moment. Under a
shared eigenbasis, risk decomposes by deployment-target direction. Information
dominance in every relevant direction is sufficient for alignment; omitting a
relevant direction yields a positive gap.

This characterization is reader-specific and restricted. It does not prove a
portable nonlinear acquisition algorithm.

## Experimental Worlds

### 1. FI-Bench: controlled paired futures

FI-Bench contains common-driver, proxy, delayed-effect, regime-switch, and
seasonal-confounding mechanisms with paired observational and intervention
futures. It is used to demonstrate forecast/intervention separation and to run
controlled active-audit tests. The main active-audit replication has five
independently trained models and ten independent 200-candidate pools per model,
giving fifty nested model--pool units. Inference resamples models and then pools
within model.

### 2. EpiCF: external agent-based policy scenarios

EpiCF provides calibrated factual/counterfactual county trajectories. The
single-policy pool has 216 candidates. The harder untouched multi-policy pool
has 648 school--occupation policy candidates across `CF--F`, `F--CF`, and
`CF--CF` combinations, each compared with the factual trajectory. There are
five disjoint county outer folds and three model seeds nested within each fold.
The paper reports pooled and worst-policy correction risks.

EpiCF is external to FI-Bench and tests zero-retuning transfer, but it remains
an agent-based benchmark rather than uncontrolled field deployment.

### 3. Causal Chambers: physical premise check

The project trains residual TCN forecasters on public wind-tunnel actuator
walks and compares edited-context predictions with measured pulse responses on
held-out walks. Observationally similar forecasters disagree in intervention
sign and magnitude. This supports the need for intervention auditing. It does
not test the ranking of active acquisition policies and does not provide
individual no-pulse counterfactuals.

## Primary Metrics and Readers

The paper reports discovery count, held-out false-claim rate, intervention-
trajectory RMSE, mean-effect error, claim rate, and where applicable
worst-policy risk.

The registered primary correction readout uses frozen query-time
representations, a class-balanced logistic gate, and a ridge trajectory head.
Fixed selected sets are also replayed through ungated ridge, radius-space 1-NN,
standardized 5-NN, ExtraTrees, and gated ExtraTrees. These sensitivity readers
test whether a result is a single-readout artifact; they are not selected
post-hoc to rescue a method.

## Baseline Vocabulary

- **ENS:** efficient nonmyopic active search. It is the strong pure-discovery
  baseline and replans after every observed label.
- **Random / mechanism-stratified / policy-stratified sampling:** outcome-
  independent representative baselines.
- **k-center / policy-stratified k-center:** geometric coverage baselines.
- **A-, D-, G-, or F-design:** reader/information-design baselines. The criteria
  themselves are established literature, not project novelty.
- **Failure-mass or uncertainty herding:** informative-representative
  acquisition baselines.
- **ICAS:** Information-Constrained Active Search, which combines ENS with a
  prefix-wise A-optimal average-information constraint.
- **RCAS:** Radius-Constrained Active Search, which combines search with a
  worst-support radius constraint.
- **CP-ENS:** completion-preserving ENS, which keeps a verified terminal
  coverage/group completion available after every accepted query.
- **DIWS:** Dual-Score Information-Witness Search, which permits controlled
  witness exchanges while preserving D/G information checks.

## Chronology of the Algorithm Line

| Internal ID | Question | Outcome |
|---|---|---|
| N28 | Is the conflict caused by severity ordering among false claims? | No. Random, diverse, and mechanism-stratified failure-only ties remain correction-poor |
| N30/N34 | Can a fixed search/representative split or clipped IPW solve it? | No all-budget gate; effective sample size and allocation remain problematic |
| N35 | Does strong horizon-aware ENS remove the issue? | No. ENS nearly saturates discovery and remains correction-poor |
| N40/N41 | Can A-optimal ICAS retain discovery and correction in controlled data? | Yes within the locked FI-Bench confirmation |
| N43 | Does locked ICAS transfer to EpiCF without retuning? | No. Discovery gains transfer, correction control fails |
| N45/N46 | Does worst-support RCAS fix the external transfer? | No. It gains failures but fails pooled/worst-policy correction gates |
| N48 | Is RCAS failure only a gated-ridge artifact? | No. Five of six fixed readers have adverse budgets; aligned 1-NN helps locally but reverses at high budget |
| N50 | Does removing scenario outcomes from query-time features erase the result? | No under official covariates; the strictest single-policy evidence weakens |
| N53 | Does exact prefix completion guarantee useful correction data? | Exact completion works, but reader stability and correction gates fail |
| N55 | Do exact partition/group support and scalar correction solve it? | No. Adaptive search can choose atypical outcomes inside every covered cell |
| N56/N57 | Is the remaining problem cross-family residual transfer and adaptive bias? | Diagnostics support that interpretation; they do not establish a method |
| N58 | Does an honest outcome-independent affine anchor solve adaptive bias? | No. It loses worst-group/effect accuracy and fails on VAR |
| N59A/N59B | Can estimator swaps or an information witness plus safe exchanges rescue the line? | No. ResComp correction and VAR discovery fail; scores do not transfer |
| N60A | Can development choose a transferable failure-score expert? | No. The chosen expert reverses on VAR |
| N60C/N60D | Can a reader-conditioned reuse-price certificate define the method? | The certified family is useful, but reader support and score attainability fail; method identity rejected |
| N61/N62 | Can theory explain the conflict more sharply? | Yes for standard ridge and a restricted alignment class; no portable algorithm follows |
| N63/N64 | What is the final paper status? | Freeze as a strong scoped principle paper; algorithmic contribution remains the main weakness |

## Why the Algorithm Line Is Still Open

The failed branches isolate five coupled obstacles:

1. failure-score rankings do not transfer reliably across generator families;
2. geometric or information certificates can be misaligned with the actual
   correction reader under misspecification;
3. outcome-adaptive search can select atypical labels even inside every
   geometrically covered group;
4. honest/randomized labels protect correction but are expensive at budgets as
   low as 5--20, while naive weighting can collapse effective sample size;
5. the measured frontier can be dominated by score-estimation regret rather
   than an intrinsic price of reusing labels.

A new method must address these obstacles as a coherent scientific object. It
cannot merely combine ENS with another known constraint.

## Evidence and Data-Isolation Boundary

- All N43/N45/N48/N50 and N53--N60 outcomes have now been viewed. They may be
  used to understand or falsify a new idea, but they cannot confirm it.
- The old N54 reserve remains sealed. No failed or retrospective branch grants
  permission to open it.
- Any new positive method claim requires a preregistered protocol, frozen code
  and thresholds, and an untouched generator family or genuinely independent
  acquisition-ranking domain.
- Query-time code may use only features declared available before a paired
  outcome is acquired. Hidden outcomes and derived false labels must not affect
  scores, feasibility, tuning, or stopping.
- Server compute is available, but compute does not repair dependence,
  leakage, multiple testing, or post-hoc method selection.

## What the Current Paper Does Not Claim

- It does not claim causal identification from edited contexts.
- It does not claim every learner ranks every audit set identically.
- It does not claim ICAS or RCAS is a successful portable method.
- It does not claim two failed support constraints exhaust all possible
  hybrids or certificates.
- It does not claim the physical study establishes active-policy rankings.
- It does not claim global novelty from a finite local literature search.

## Required Zero-Context Checkpoint

Before proposing an algorithm, a reviewer should be able to reconstruct:

1. the observational-versus-interventional distinction;
2. what one expensive query reveals;
3. the exact difference between `D(S)` and `R_g(S)`;
4. why the same-label constraint matters;
5. the scope and limitation of Proposition 1 and N62;
6. the roles of FI-Bench, EpiCF, and Causal Chambers;
7. why ENS, ICAS, RCAS, CP-ENS, honest affine, DIWS, and reuse price failed;
8. which results are viewed and therefore non-confirmatory for a new method;
9. what would constitute a legal prospective success.

If any of these cannot be stated without unexplained internal shorthand, read
the cited paper and decision artifacts before continuing.
