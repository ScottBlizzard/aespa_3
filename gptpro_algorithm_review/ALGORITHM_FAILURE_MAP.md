# Algorithm Failure Map and Breakthrough Boundary

This document assumes no project history but uses compact internal labels.
Read `gptpro_algorithm_review/PROJECT_PRIMER.md` first for the task definition,
dataset roles, metric definitions, glossary, and N28--N64 chronology.

## Central Research Object

One expensive query reveals a paired intervention outcome. That same query has
two immediate jobs:

1. discover whether the audited intervention claim is false; and
2. provide outcome data for a declared correction reader evaluated on held-out
   deployment claims.

For a queried set `S` of size `B`, the paper separates discovery utility
`D(S)` from correction risk `R_g(S)`. Proposition 1 gives arbitrary separation
for a standard ridge reader. N62 then shows, in a restricted shared-eigenbasis
linear class, that alignment is reader-direction dependent. The algorithmic
challenge is therefore not generic diversity. It is to use only query-time
information to acquire failures while preserving the information required by
the named reader under distribution and family shift.

## What Has Already Failed

| Branch | Intended mechanism | What worked | Decisive failure | Scientific consequence |
|---|---|---|---|---|
| ENS / N35 | Nonmyopic rare-failure search | Strong discovery yield | Selected outcomes were poor correction data | Pure discovery is a necessary baseline, not a joint method |
| ICAS / N40--N43 | Admit ENS queries only under A-optimal average-information control | Exact query-time linear information accounting | The calibrated proxy did not transfer to EpiCF correction; it did not remove the frontier | A-optimality is valid only for its stated reader/model, not as a universal support certificate |
| RCAS / N45--N48 | Constrain worst-case radius in a fixed query-time representation | Explicit nearest-neighbor coverage bound | Multi-policy external correction remained adverse for five of six readers; 1-NN helped only at low budgets and reversed later | Radius coverage is reader- and budget-dependent, not a portable fix |
| Completion-preserving CP-ENS / N53 | Keep an exact size-`B` terminal coverage/group witness after every adaptive query | Zero hidden-label violations, zero accepted-prefix certificate failures | Primary trajectory reader became numerically unstable; stable VAR and scalar-reader replays missed all-budget gates | Prefix feasibility is not correction validity |
| Partition completion / N55 | Exact group/partition support plus adaptive search | Every terminal set satisfied the declared cells/groups | Adaptive search chose atypical points inside covered cells; pooled or worst-group correction exceeded static design | Input coverage cannot remove outcome-adaptive selection bias |
| Honest affine anchor / N58 | Train correction only on an outcome-independent information anchor; spend the rest on search | ResComp discovery stayed above 80% of ENS and pooled binary risk was often close | ResComp worst-group risk/effect MAE failed; VAR was dominated and lost discovery | Honest splitting alone wastes scarce labels and does not create a transferable residual model |
| DIWS / N59B | Maintain a full terminal witness; allow score-safe same-group exchanges while preserving D/G efficiency | D-efficiency and G-risk remained near static design | ResComp correction gates and VAR discovery gates failed; failure scores did not transfer | Good information geometry cannot compensate for a bad cross-family failure belief |
| Failure experts / N60A | Select a query-time failure expert from development | Positive discovery gains on ResComp | The chosen expert was negative at every VAR budget | Score selection itself is family-specific |
| Reader-conditioned reuse price / N60C--N60D | Certify the best discovery attainable inside a reader-sufficient family and decompose loss | Certified family was useful; oracle intrinsic price was near zero | Reader-support gate and score-attainability gate failed; observed loss was dominated by score regret | The bottleneck is not merely an intrinsic Pareto tradeoff; it is transferable estimation plus reader validity |
| N61--N62 theory | Explain when discovery and correction align for a named linear reader | Exact standard-ridge separation and directional risk identity | No portable acquisition algorithm follows from the restricted characterization | Strong theory raises the principle paper, but leaves method novelty at 5.8/10 |

## Root Bottlenecks

### 1. Query-time score transfer

The failure posterior is accurate enough in some development families but can
reverse ranking in another family. A new policy cannot assume a point estimate
`p_hat(i)` is portable. It needs a justified uncertainty set, invariance,
online identification mechanism, or a minimax/abstaining response.

### 2. Certificate-to-reader mismatch

A-optimality, radius, partition balance, D-efficiency, and G-risk certify
different geometries. None certifies realized correction for a misspecified,
nonlinear, gated, or unstable reader. Every guarantee must name the reader,
target, deployment distribution/groups, realizability or approximation slack,
and stability assumptions.

### 3. Adaptive selection within feasible support

An outcome-adaptive policy can satisfy every geometric cell and still select
atypical labels inside each cell. Exact support completion is therefore weaker
than learning from adaptively selected outcomes. Any correction theorem must
control this dependence, use an honest/randomized component with viable
effective sample size, or explicitly model the finite-population selection
mechanism.

### 4. Low-budget label reuse

Pure sample splitting protects correction but discards adaptive outcomes from
training and can be dominated. Naive IPW/positive-support policies suffered
effective-sample-size collapse. A credible method must quantify the price of
randomization/honesty at budgets as low as 5--20 rather than hide it at large
`B`.

### 5. Target and representation instability

The 40-step trajectory target was numerically fragile even with full labels.
Scalar mean-effect correction is attainable, but the selected-set problem
remains. A proposal must decide whether the correction target is trajectory,
effect, false-claim probability, or abstention, and prove that its query-time
representation can support that exact target.

### 6. Intrinsic conflict versus estimation regret

N60D found small oracle reuse price but much larger score regret on viewed
families. A new paper cannot claim an unavoidable empirical Pareto frontier
when the observed frontier may mainly reflect failure-score error. The method
and theorem should separate these sources.

## Non-Negotiable Design Contract

A high-ceiling algorithm must specify all of the following before fresh data:

1. **Information set:** every feature available before querying and a test that
   output is invariant to hidden outcomes.
2. **Correction estimand and reader:** exact target, hypothesis class, training
   rule, loss, deployment reference, and groups.
3. **Adaptive-data treatment:** randomization, propensities, martingale/design
   argument, robust uncertainty set, honest subset, or a proof that no such
   correction is needed under explicit assumptions.
4. **Terminal and prefix semantics:** whether the certificate holds for every
   prefix or only at budget `B`, and whether a verified completion witness is
   required.
5. **Failure-score uncertainty:** how transfer error is represented and how the
   policy behaves when rankings are unidentified.
6. **Computational contract:** exact or approximate optimization, complexity,
   solver status handling, and deterministic fallback/abstention.
7. **Falsifiable theorem:** a statement stronger than assembling known active
   search, optimal design, active risk control, or debiasing components.
8. **Prospective gate:** untouched-family performance with zero post-result
   retuning and predeclared comparisons.

## Literature Collision Boundary

The following are already occupied and cannot be sold as the new idea:

- nonmyopic or constrained active search;
- informative/representative acquisition or uncertainty herding;
- Pareto active learning and plotting a discovery--risk frontier;
- active testing plus learning under one annotation budget;
- contextual failure prioritization;
- A/D/E/G/F-optimal design or exact mixed-integer design;
- adaptive-data debiasing, IPW, doubly robust estimation, or W-decorrelation;
- active finite-sample risk control;
- using discovered failures for feedback or repair;
- completion preservation or group/matroid constraints in isolation.

The novelty must be a new mathematical object, theorem, algorithmic coupling,
or impossibility/abstention result specific to paired intervention audits, and
it must be checked against current primary literature beyond the local search.

## Prospective Success Gates

The precise thresholds may be revised only before data are opened, but the
logic may not be weakened afterward.

### Theory gate

- state a reader-scoped correction or abstention guarantee with misspecification
  slack;
- separate intrinsic reuse price from score-estimation/adaptation regret;
- give a nontrivial regime where the proposed policy is strictly better than
  pure search and static design, or prove when no such regime exists;
- identify assumptions that are observable/testable at query time.

### Legality and implementation gate

- zero hidden-label leakage and deterministic reproduction of all selections;
- no solver `UNKNOWN` accepted as feasible;
- every claimed prefix/terminal certificate validated independently;
- complexity and fallback behavior reported.

### Empirical gate

- compare against ENS, random, mechanism/policy stratification, exact group
  k-center, static A/D/G or F-design, failure-mass/uncertainty herding, and the
  closest adaptive-data baseline permitted by the model;
- report discoveries, pooled correction, worst-group correction, continuous
  effect error, uncertainty intervals, and computation;
- preserve a meaningful fraction of ENS discovery at every declared budget
  while meeting correction gates at every budget, not just on average;
- pass on an untouched generator family or genuinely independent physical/field
  acquisition-ranking domain with zero retuning;
- replay fixed selections through multiple readers only as sensitivity, not as
  a way to choose the winner after seeing outcomes.

## Kill Criteria

Abandon or reframe the algorithm if any of these occurs:

1. novelty reduces to a weighted sum or known design criterion plus ENS;
2. the theorem assumes the unknown outcomes or a representation learned from
   the confirmation labels;
3. full-label correction is unattainable for the declared reader/target;
4. a static design Pareto-dominates the method at any preregistered key budget;
5. cross-family score ranking reverses without a valid uncertainty/abstention
   mechanism;
6. gains require family-specific hyperparameter or reader selection;
7. the only positive evidence comes from N53--N60 viewed caches;
8. no exact claim remains after closest-work comparison.

The acceptable fallback is an even stronger principle/impossibility paper.
It is not acceptable to call a failed or post-hoc selector a method
contribution.
