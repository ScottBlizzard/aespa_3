# N61 Manuscript Claim Audit

Date: 2026-07-13  
Target: `aaai2027/paper.pdf`  
SHA-256: `78704c076c2c7c37cb2b1f7f490e29d17dce04f62180aab3af0bd1e159a6c5ab`  
Decision: `PASS_SCOPED_MANUSCRIPT`

## Artifact Gate

- The PDF compiles with `pdflatex`, BibTeX, and two final `pdflatex` passes.
- The final artifact has eight pages. Main text ends on page 7 and the first
  extracted text on page 8 is `References`.
- The log has no overfull box, undefined citation, undefined reference, or
  multiply-defined-label warning. Five underfull text boxes and one underfull
  page box remain; inspection of all eight rendered pages found no clipping,
  overlap, unreadable panel, or broken column.
- Figure 2 remains legible as the main four-panel result, Table 1 remains
  readable on the same page, and the page-7 ledger/conclusion boundary is
  visually stable.
- The project interpreter reports `137 passed, 5 skipped`. The isolated
  document-tool Python lacks `pytest`; that environment error is not a failed
  project test.

## Standard-Ridge Proposition Audit

| Check | Resolution | Verdict |
|---|---|---|
| Quantifiers | The statement fixes every integer `B >= 1`, `G > 0`, and finite fixed `lambda >= 0`. | pass |
| Unique discovery optimum | The pool has exactly `B` false probes and the budget is `B`; attaining discovery `B` therefore requires all and only those probes. | pass |
| False/valid labels | All claims predict `M`; failure targets are zero and representative targets are `M`, with `M > max(sqrt(G), theta)`. | pass |
| Conventional ridge | The fitted reader uses squared loss, an unpenalized intercept, and slope penalty `lambda ||beta||^2`. | pass |
| `lambda = 0` ambiguity | The minimum-norm slope convention selects `(a,beta)=(0,0)` on failures and `(M,0)` on representatives. | pass |
| Exact risk | Uniform deployment on `(e_j,M)` gives `R(S_F)=M^2`, `R(S_R)=0`, and gap `M^2>G`. | pass |
| No-intercept sensitivity | The supplement derives gap `M^2(1+2 lambda)/(1+lambda)^2`, positive for every fixed finite `lambda`. | pass |
| Executable verification | Twenty-three tests cover multiple budgets, gaps, penalties, both intercept conventions, exact combinatorics, and actual `sklearn.linear_model.Ridge`. | pass |
| Scope | The paper calls this a worst-case standard-reader construction, not a learner-independent impossibility theorem. | pass |

## Manuscript Claim Ledger

| ID | Reader-facing claim | Evidence and strict objection | Verdict |
|---|---|---|---|
| M1 | The same costly intervention outcomes can be used for discovery and held-out correction. | The query contract, selected-key logs, and correction split define the two cumulative utilities. This is not a prevalence estimator. | supported |
| M2 | Their optima can separate arbitrarily under a standard ridge reader. | N61 supplies a unique discovery optimum and exact finite risks for conventional ridge. It does not cover every learner. | supported with adjacent scope |
| M3 | The empirical conflict survives neutral ties and strong search. | N28 removes severity tie-breaking; N29/N35 use five forecasters and ten pools per forecaster with hierarchical inference. Fifty model--pool units are not fifty independent models. | supported |
| M4 | Average-information control passes controlled confirmation but fails zero-retuning external all-budget control. | N41 and N43 support the binary-risk statement; continuous error is not promoted into a universal guarantee. | supported |
| M5 | Worst-support radius preserves discovery but fails external all-budget correction control. | N45 supports pointwise discovery gains, pooled/worst-policy gate failures, and adverse trajectory error. Diagnostics are described as accompanying the failure, not identifying its cause. | supported |
| M6 | The radius result is not confined to gated ridge, but remains learner-dependent. | N48 replays fixed N45 selections through six readers; five satisfy the conflict rule, while aligned 1-NN helps at low budgets and reverses at B120. This is same-fold sensitivity, not fresh confirmation. | supported |
| M7 | Official EpiCF inputs preserve the reported transfer-failure patterns. | N50 removes scenario outcomes; removal of all simulator states weakens single-policy evidence. The paper does not claim deployment-interface robustness. | supported |
| M8 | Physical data support the need for intervention auditing. | N31/N36 show observationally competitive residual TCNs disagree under measured pulses on two walk holdouts. They do not test the discovery--correction ranking or identify individual counterfactuals. | supported as premise only |
| M9 | One-step radius feasibility need not imply a terminal certificate. | The finite `{0,10,20}` construction is exact. Prefix extendibility is a design requirement, not a validated efficient algorithm. | supported |
| M10 | Discovery, population estimation, and correction should be reported separately. | The first two experimental rankings differ; adaptive prevalence additionally requires active-testing estimators. This is an operational implication, not an estimator contribution. | supported |

## Repairs Made During This Audit

1. Replaced `fifty pools` in the contribution list with `fifty model--pool
   units` so nesting cannot be mistaken for fifty independent models.
2. Restored the qualifier `Reported consequential choices` in the
   reproducibility section.
3. Removed the physical experiment from the list of settings in which the
   discovery--correction ranking survives. It now separately supports the audit
   premise.
4. Bound the six-reader statement only to the fixed worst-support selections;
   the linear average-information study did not receive that replay.

## Forbidden Promotions

The current artifact must not claim any of the following:

- learner-independent impossibility;
- a successful general selector or portable support certificate;
- physical replication of the acquisition ranking;
- fifty independent empirical models or fifteen independent EpiCF folds;
- deployment robustness after simulator-state removal;
- prevalence in uncontrolled deployment;
- fresh confirmation from the N48 fixed-selection replay; or
- a successful N60C/N60D method.

## Residual Reviewer Risk

N61 removes the artificial coordinate-lookup objection and materially raises
technical credibility. It does not remove the paper's real ceiling: the theorem
is still an existence construction, no necessary-and-sufficient alignment
condition is known, the best support-constrained algorithms fail transfer, and
the central ranking has no real physical acquisition pool. These limitations
are explicit rather than hidden contradictions.

