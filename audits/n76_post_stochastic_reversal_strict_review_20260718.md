# N76 Post-Stochastic-Reversal Strict Review

Date: 2026-07-18

Manuscript: `When an Informative Record Delays Release under Mandatory Response Reuse`

Decision: `CLOSE_WITH_TEXTUAL_REPAIR_NO_N77`

## Executive assessment

N76 closes the decisive gap identified after N75. The paper no longer supports
its title only through an integer completion surrogate: it now gives a genuine
fixed-confidence comparison of optimal expected future queries. The added
record has the same positive diagnostic law as every other record, its
diagnostic value remains available, and the post-record lower bound is
independent of diagnostic outcomes. The result is narrow but real.

One theorem-level wording ambiguity was found during this review. A value
written as `V_delta(c)` cannot generally be a function of action counts alone
after diagnostic values have been observed. The frozen N76 theory correctly
defines the comparison ex ante over the freshly drawn initial diagnostics, but
the manuscript initially omitted that probability-space qualifier. The main
proposition and supplement were repaired to define an initial ledger with
prescribed counts that is freshly drawn and revealed, with correctness joint
over initialization and continuation. No experiment or N77 is needed.

## Reviewer 1: Theory correctness

### Major issue, repaired

**Initial-state ambiguity.** The pre-record formula subtracts one sample from a
gambler's-ruin hitting time averaged over the first diagnostic draw. It is not
a conditional value for every realized diagnostic history. Calling it the
value "from retained counts" could therefore be read as an invalid state
compression.

**Resolution.** The paper now defines `V_delta(c)` as the ex-ante optimum for a
freshly drawn and revealed initial ledger of prescribed action counts, with
joint correctness over initialization and continuation. This exactly matches
the frozen theorem and simulation protocol.

### Correct parts

- Both actions have the identical binary diagnostic channel and KL
  `(1-2 epsilon) log((1-epsilon)/epsilon) > 0`.
- The scalar reader has unique minimizer `w(p)=p` and Hessian one.
- The safe set is exactly the two endpoint intervals.
- From `(0,1)`, action-2-only continuation is pathwise reader-safe.
- Its wrong-boundary probability is exactly `r^m/(1+r^m)`.
- Its expected future length is the standard biased-walk hitting time minus the
  one retained initial record.
- From `(1,1)`, no release can be reader-safe before `D-2` additions, regardless
  of policy adaptation or diagnostic outcomes.
- A finite post-record valid policy exists, so the comparison is not created by
  infeasibility.

Residual theory risk is low. The theorem is existential and ex ante; it does
not characterize conditional values for arbitrary realized ledgers.

## Reviewer 2: Novelty and collision

The closest occupied areas are classical fixed-confidence stopping, trusted
offline-data BAI, biased-history BAI, constrained sensing, sticky tracking, and
negative value of information in other decision problems. The manuscript does
not claim a new SPRT, a first negative-value-of-information result, or generic
constrained-bandit novelty.

The surviving contribution is specific and distinguishable:

> Under mandatory paired-response reuse, one additional diagnostically trusted
> and equally informative atomic record can strictly increase the optimal
> expected future queries needed for a jointly correct and reader-safe release.

The mechanism is neither corrupted data nor an exogenous action price. The
diagnostic field helps identification; the immutable paired correction creates
reader-allocation debt. No inspected primary source states this result in the
same form.

Residual novelty risk is medium-low because the construction is deliberately
small and synthetic. The paper controls this by making the contract,
free-disposal failure, and fixed-confidence consequence the novelty, not the
binary walk or reader algebra.

## Reviewer 3: Linear readability and evidence

The human-readable line is now coherent:

1. define the complete-record contract and its split-use falsifier;
2. prove an exact mandatory-reuse characteristic-time tax;
3. show that strongly convex reader geometry can disconnect safe allocations;
4. price finite-history release through ledger-conditioned KL completion;
5. prove loss of free disposal at count level and fixed-confidence expected
   query level;
6. recover conditional first-order performance with component persistence and
   a ledger-measurable release certificate.

The title claim appears numerically in the abstract, conceptually in the
introduction, formally in Proposition 2, and completely in Supplementary
Proposition 4. The figures support the contract, viable-information tax,
disconnected geometry, component crossover, and vanishing guard overhead.
Monte Carlo is explicitly an independent finite check rather than the proof.

Residual readability risk is moderate only because the paper is theorem-dense
and Proposition 2 appears late. Moving it earlier would break the dependency on
the completion definition and weaken the current progression. The abstract and
contribution paragraph provide sufficient advance notice.

## Claim-response audit

| Reviewer objection | Paper response | Status |
|---|---|---|
| The added record may be diagnostically worse. | Both actions have identical diagnostic laws and equal positive KL. | closed |
| The result is only an integer surrogate. | N76 proves a fixed-confidence expected-query reversal. | closed |
| The pre-record procedure may violate reader safety. | It queries action 2 only, keeping reader fraction zero pathwise. | closed |
| The post lower bound may depend on unlucky observations. | The `D-2` alignment bound is deterministic and outcome-independent. | closed |
| `V_delta(c)` suppresses observed diagnostic history. | Repaired as an ex-ante initial-ledger value with joint correctness. | closed |
| The post problem may be infeasible. | A finite action-1 continuation enters and remains in the right component. | closed |
| Simulation is being used as proof. | Exact gambler's-ruin and geometric bounds prove the result; simulation is labelled a finite check. | closed |
| The algorithm assumes unavailable population risk. | The release rule consumes a supplied ledger-measurable uniform certificate. | closed conditionally |
| The theorem claims generic readers or practical prevalence. | Limits explicitly restrict it to the constructed family and synthetic evidence. | closed |
| Negative value of information is broadly known. | The paper claims only mandatory-reuse expected-query reversal, not first negative information value. | closed |

## Final recommendation

Do not open N77. Recompile, regenerate visual renders, rerun the independent
N76 audit and full source tests, then freeze the submission state. A new
experiment would add breadth but would not repair a remaining title-level
logical gap.
