# Strict Claim-Evidence and Main-Text Promotion Audit

Date: 2026-07-23

Decision: `PASS_AFTER_MAIN_TEXT_PROMOTION`

## Audit rule

Every externally checkable main-text claim must be supported by at least one of:

1. a theorem, proposition, or exact construction stated in the main paper;
2. a locked finite experiment reported numerically in the main paper;
3. a cited ownership or scope statement.

The reverse audit asks whether each strong N66--N76 result either appears in
the main paper or has a documented reason for exclusion. Monte Carlo never
proves rare-event correctness, mathematical novelty, or external prevalence.

## Forward claim-to-evidence audit

| ID | Authorized main claim | Main-paper support | Strongest finite support | Status |
|---|---|---|---|---|
| C1 | Mandatory paired-response reuse is an append-only, no-post-response-exclusion contract. | Definition 1 and Figure 1. | Executable ledgers retain every response in N66--N76. | supported conditionally |
| C2 | Continuation nesting implies free disposal, and split use supplies the lift. | Theorem 1 and its epsilon-optimal continuation argument. | Not experiment-dependent. | supported exactly |
| C3 | The bounded paired family has exact viable fixed-confidence characteristic time. | Theorem 2, stopped-transcript proof idea, and matching interior-mixture test. | N66: 24/24 locked Wald audits; N67: all 20 large-boundary cells pass. | supported within the stated family |
| C4 | Reader viability creates a strict 2.78x characteristic-time tax and three tolerance regimes. | Exact optimizer, Eq. (9), closed-form path, and Figure 2a-b. | N66 grid contains 21 infeasible, 51 strict-tax, and 9 no-tax cells. | supported exactly |
| C5 | Strong convexity gives a unique reader but need not give a convex reader-safe design set; diagnostic information alone is insufficient. | Theorem 3, two correction worlds with identical diagnostic laws, and exact ridge risks. | Exact rational ridge reconstruction. | supported as an existence separation |
| C6 | Averaging valid global information oracles can be reader-unsafe in a unique-answer problem. | Exact endpoint/midpoint risks and Figure 3a. | N70: phase-balanced averaging 0/54,000 safe; sticky endpoints 108,000/108,000 safe at identical stopping times. | strongly supported witness |
| C7 | Ledger-conditioned KL completion is exact for divisible deterministic completion and lower-bounds the stated convex candidate-conditioned stopping rules. | Proposition 1 and its visible assumptions. | N74 dense-grid reconstruction and 13/13 locked gates. | supported; stochastic equality not claimed |
| C8 | Counts and evidence jointly select the fastest safe component. | The two terms of \(T_{\mathrm{KL}}\), Figure 3b, and discussion. | N74: 79.14x low-boundary information-only penalty and 2.430x high-boundary transition-only penalty; MC ratios 75.73x/2.434x. | strongly supported witness |
| C9 | One equally informative immutable record can increase exact remaining count work by any prescribed \(M\). | Proposition 2 and the scalar strongly convex reader family. | N75: all 12 locked \((r,M)\) cells, including \(M\in\{1,10,100,1000\}\); frozen ridge 1 to 34. | supported exactly |
| C10 | The free-disposal reversal holds for optimal fixed-confidence expected future queries. | Proposition 2 with the ex-ante initial-ledger definition. | N76: \(V_0\le1.209945<4\le V_1\), gap \(>2.790055\), ratio \(>3.305936\), 800,000 safe releases. | title-level claim closed |
| C11 | Finite attainability is a real restriction, not cosmetic notation. | Theorem 4 explicitly optimizes against \(I_\theta^{\mathrm{fin}}\). | N68: population/attainable information 2.6494/0.8548, 3.099x inflation, rational-block coefficient error 0.13% at \(L=10^5\). | supported stress test |
| C12 | Given supplied components, blocks, and a valid sharp certificate, component persistence is correct, terminating, release-safe, and first-order achievable. | Algorithm 1, Theorem 4, and guarantee intuition. | N69 Part B: 8/8 gates; 108,000 exact-certificate checks; at \(L=1000\), oracle gaps 0.17%/0.54%. | supported conditionally |
| C13 | The guard is necessary at finite boundaries but has vanishing normalized overhead in the witness. | Allocation/certificate release guards and Figure 3c. | At \(L=30\), diagnostic-only safety is 168/15,000 and 0/15,000 versus guarded 30,000/30,000; at \(L=1000\), delays are 0/0.00121. | supported within the ridge witness |

## Abstract and introduction closure

| Statement | Evidence anchor | Result |
|---|---|---|
| Free disposal can fail under mandatory reuse. | Theorem 1 boundary plus Proposition 2 reversal. | closed |
| The characteristic-time inflation is 2.78x. | Theorem 2, exact canonical optimizer, Figure 2, N66--N67. | closed |
| Expected future queries rise from at most 1.21 to at least 4. | Proposition 2 and N76 exact calculation. | closed |
| Any prescribed count increase is realizable. | Proposition 2 and N75 family audit through \(M=1000\). | closed |
| Reader-safe mixtures can be disconnected. | Exact ridge risks/components and Figure 3a. | closed |
| Fastest component depends on ledger and evidence. | Proposition 1, exact crossover, Figure 3b, N74. | closed |
| Certified persistence recovers conditional first-order achievability. | Algorithm 1, Theorem 4, N68--N70/N74. | closed conditionally |

## Reverse evidence-to-main-text audit

| Evidence packet | Strongest result | Main-text disposition |
|---|---|---|
| N66 | 24 finite Wald audits and three-regime robustness grid. | Rate convergence is in Figure 2 and Numerical Experiments; regime counts remain secondary because the exact phase path is stronger. |
| N67 | Positive interior slack reaches 0.9842 safety versus 0.5225 at the boundary, with both Wilson intervals. | Promoted in Figure 2 and the main numerical paragraph. |
| N68 | Irrational population optimum creates 3.099x finite-attainability inflation; block test matches within 0.13%. | Promoted to the main numerical paragraph because it explains \(I_\theta^{\mathrm{fin}}\). |
| N69 | Original Part A missed one phase-balance gate; Part B passed 8/8. | Failed Part A is not used. Part B supplies the finite guard ablation and certified-persistence evidence. |
| N70 | Balanced oracle averaging has 0/54,000 safe releases; sticky endpoints have 108,000/108,000. | Promoted to Table 2 and the main numerical paragraph. |
| N72 | Exact directional transition debts and first component-entry counts. | The exact zero-boundary formula is in Proposition 1. Instance-specific 16.88/32.36 debts are omitted because N74's boundary-dependent reversal is the stronger main-line result. |
| N73 | Proof, certificate-interface, source, and layout audit. | Used as verification metadata, not presented as scientific evidence. |
| N74 | Exact crossover, 79.14x/2.430x penalties, finite ratios, no cap/alignment/safety violations, MCSE below 1%. | Promoted to Figure 3, Table 2, and Numerical Experiments. Raw additions are omitted because the ratios express the comparison more directly. |
| N75 | Arbitrary \(M\), frozen 1-to-34 reversal, split-use cost 0. | Promoted to Proposition 2, its explanation, Table 2, and Numerical Experiments. |
| N76 | Exact expected-query gap \(>2.790055\), ratio \(>3.305936\), wrong probability \(1/362\), and 800,000 safe checks. | Promoted to Proposition 2, Table 2, and Numerical Experiments. |

## Claims deliberately not made

- Mandatory reuse is common, universal, legally required, or externally
  prevalent.
- The method automatically discovers safe components, rational blocks, or a
  uniformly valid certificate.
- \(T_{\mathrm{KL}}\) is a general stochastic expected stopping-time equality.
- Zero observed identification errors validate an exponentially small error
  probability.
- Reader safety holds throughout component transitions.
- Synthetic witnesses constitute an application benchmark.

These are evidence absences with explicit scope controls, not unresolved claims.

## Repairs made in this audit

- Corrected Table 2 from “four claims” to six actual evidence rows.
- Defined \(V_0,V_1\) at the locked error level \(1/362\).
- Separated N76's 800,000 safe fixed-confidence releases from Algorithm 1's
  108,000 exact-certificate checks.
- Promoted N68 finite attainability and N70 oracle-averaging controls.
- Promoted the N75 \(M\)-range and N76 exact expected gap and ratio.
- Added the N74 relative-MCSE lock and retained its analytic/Monte Carlo ratios.

No major main-text claim remains without a proof object, locked finite
signature, or explicit scope statement.
