# N60C Claim--Evidence Audit

Date: 2026-07-13  
Inputs: `aaai2027/paper.tex`, N49 strict review, GPTPro review, C1--C46,
and N52--N60A artifacts  
Status: claim reset; no fresh response authorized

## Linear Reviewer Read

The current manuscript has one coherent negative-result line:

```text
edited-context forecasts create intervention claims;
paired outcomes are expensive;
failure discovery and downstream correction reuse the same labels;
their optima can separate;
the separation survives strong search and neutral tie rules;
two plausible support certificates fail zero-retuning transfer;
therefore discovery, estimation, and correction must be reported separately.
```

This is substantially stronger than the original benchmark/ACST identity. It
is already a defensible AAAI paper. It is not yet a high-ceiling general-ML
paper because the formal result is a specified-learner existence construction
and no constructive algorithm survives all readers and domains.

## Claim Audit

| ID | Current claim | Evidence in the paper | Strict objection | Status after N60A |
|---|---|---|---|---|
| P1 | Forecast accuracy does not identify intervention competence. | FI-Bench model comparisons and two Causal Chambers walk holdouts. | Established causal motivation; the physical study does not test acquisition. | Supported premise, not novelty. |
| P2 | The same intervention labels have distinct discovery and correction utilities. | Formal definitions, Proposition 1, neutral failure-only tie tests, ENS, five forecasters and fifty pools. | Distinct losses alone are not novel; Proposition 1 is learner-specific. | Strong central phenomenon, incomplete characterization. |
| P3 | Discovery-optimal labels can be arbitrarily correction-poor. | Unique finite optimum for coordinate lookup; large empirical gaps for gated ridge and five adverse reader sensitivities. | Existence does not give necessary/sufficient alignment conditions; reader replay is not fresh confirmation. | Supported only at the stated learner-relative scope. |
| P4 | Strong active search does not remove the conflict. | Horizon-aware ENS nearly saturates discovery but remains correction-poor. | This can be read as familiar adaptive-sampling bias. | Supported; must foreground cumulative same-budget discovery and reuse. |
| P5 | Average-information and radius support are not portable correction certificates. | Controlled confirmation followed by EpiCF zero-retuning failures; pooled/worst-policy and continuous risks. | Two proxies are not an exhaustive support taxonomy. | Strong falsification, not universal impossibility. |
| P6 | Reader alignment can help locally but does not guarantee all-budget transfer. | Six fixed-selection readers; radius-aligned 1-NN reverses at B120. | Same selections and domain were already viewed. | Valid sensitivity, explicitly post-confirmation. |
| P7 | Prefix extendibility is required for a terminal support guarantee. | Counterexample and induction argument. | No validated constructive policy in the manuscript. | Formal design requirement only. |
| P8 | A completion-preserving information witness can reconcile discovery and correction. | N59B structural checks. | Outcome result fails: ResComp correction and VAR discovery. | Rejected; must not enter the paper as a successful method. |
| P9 | Development evidence can choose a transferable failure guard. | N60A context-versus-tail diagnosis. | VAR reversal remains despite 19/19 context choices. | Rejected; DIWS branch closed. |

## What N52--N60A Adds

The independent Interfere branch cannot be used as a hidden method success, but
it sharpens the scientific diagnosis:

1. Exact completion and information certificates can be implemented without
   hidden-label leakage or solver ambiguity.
2. A certificate tied to a misspecified reader can be structurally valid while
   realized correction still fails.
3. A selector can gain discovery on ResComp and lose it on VAR under the same
   score family and budgets.
4. The failure decomposes into two distinct quantities: the intrinsic cost of
   requiring reusable support and the estimation error of the failure score.
5. Development AP rejects the geometric tail expert in every cell but still
   cannot prevent the VAR discovery reversal. This makes another hand-built
   score indefensible.

The fourth point is the only credible route to a higher theorem-and-algorithm
ceiling. The current paper measures a frontier after the fact; it does not
define or certify the price paid for making a discovery set reusable by a
declared reader.

## Unanswered Reviewer Questions

| Question | Current response | Remaining work |
|---|---|---|
| When do discovery and correction align? | Only examples and failed proxies. | Define a reader-relative zero-price condition and a nonzero-price certificate. |
| How much conflict is intrinsic rather than caused by a bad score? | N59A/N60A show selector misspecification but not the attainable optimum. | Separate oracle reuse price from score-estimation regret. |
| What should an auditor do when one set cannot serve both uses? | Report three utilities separately. | Return a certified frontier or abstain from a reuse claim. |
| Is there an algorithmic contribution beyond active search/design? | No retained win. | Exact finite-pool price computation plus uncertainty-aware certification, if feasible. |
| Does the central ranking hold in a real intervention pool? | No; physical evidence supports only the premise. | Remains a ceiling limiter even if the formal reset succeeds. |

## Presentation Audit

The title and RQ order are strong. The abstract is still too dense: it spends
most of its evidence budget on two failed policy implementations before stating
the reusable scientific object. Figure 1 consumes a full-width slot for P1,
which is motivation rather than novelty. Figure 2 is the true main result but
requires decoding policy names, gates, six readers, and two transfer stages.

A high-ceiling rewrite should move the formal conflict quantity and its
attainable frontier into the first figure. FI-Bench and physical evidence then
become controlled and external support for one theorem-driven line, not parallel
contributions.

## Audit Decision

```text
KEEP: same-budget discovery--correction conflict, strong-search evidence,
      stopped-tuning falsification, physical premise evidence.
DROP: any successful ICAS/RCAS/DIWS claim, universal support language,
      benchmark-first identity, another failure-score heuristic.
BUILD: a reader-conditioned price-of-reuse object that separates intrinsic
       conflict from failure-score estimation error and can return abstention.
```

Until that object passes a viewed-data feasibility gate, the current negative
paper remains the canonical manuscript and no fresh experiment is authorized.
