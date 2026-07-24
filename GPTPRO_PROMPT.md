# GPT Pro Prompt

The full prompt is reproduced here for provenance. The same text can be pasted
into the GPT Pro conversation after providing this GitHub branch.

---

You are the principal author and the most demanding internal reviewer of an
AAAI-27 theory-and-algorithm paper. Treat this repository as completely new:
you have never seen this project, its earlier drafts, or any prior discussion.

Your task is to perform the strongest possible end-to-end reconstruction of
the paper using only the theory, locked experiments, figures, literature, and
rules in this branch. This is not a request for cosmetic polishing. You may
rewrite `manuscript/paper.tex` from the first sentence to the last, reorder
sections and theorem presentation, replace transitions, redesign the
contribution framing, remove weak material, promote underused strong evidence,
and revise figures/tables/captions when existing assets support the change.
The goal is to make the existing work achieve its maximum defensible
scientific value without running or proposing any additional experiment.

Read the files in the exact order specified by `README.md`. Before editing,
infer the single strongest thesis and the best linear reviewer story. A human
reviewer reads title, abstract, introduction, related work, formulation,
theorems/method, experiments, and limitations in sequence. At every stage,
anticipate the question created in the reviewer's mind and make the next
section answer it. The final paper must feel like one necessary argument, not
a collection of clever constructions.

The central challenge is to make reviewers understand and accept why the
problem matters, why it is not a renamed version of controlled sensing, safe
active learning, downstream-aware acquisition, sticky tracking, or costly
best-arm identification, why the title-level reversal is genuinely
counterintuitive and technically substantive, and why ledger-conditioned
completion plus certified component persistence is the natural recovery
rather than generic bisection attached after the fact.

Non-negotiable scientific constraints:

1. Use no new experiments, data, theorems, lemmas, citations, numerical
   results, or real-world applications.
2. Do not mention BMT, N77, VIC-1911, CAR-NK, HCQ-Par-4, or any failed public
   data search in the manuscript.
3. Do not turn the work into a benchmark paper and do not imply prevalence.
4. Every claim and number must be authorized by
   `EVIDENCE_AND_CLAIM_LEDGER.md` and the current theorem statements.
5. Preserve all scope distinctions: divisible completion versus stochastic
   lower bound; supplied components/blocks/certificates versus discovery;
   conditional achievability versus matching equality; release safety versus
   transition safety; exact proof versus finite audit.
6. Preserve the repaired assumption that each cached set in conditional
   component achievability is the connected component of the reader-safe set
   containing its target block, and that the population risk map is the
   locally Lipschitz object.
7. Keep the current title exactly. Because abstract registration has closed,
   keep the abstract materially consistent with the current registered
   scientific identity and claims. You may make it clearer and tighter, but
   place any materially different title/abstract proposal in
   `REWRITE_RATIONALE.md`, not in the submission source.

Non-negotiable AAAI-27 constraints:

1. Follow `rules/AAAI_2027_STRICT_SUBMISSION_RULES.md` as authoritative.
2. Use at most seven pages for all non-reference content. Pages 8--9 may
   contain references only.
3. Remove every issue in `STRICT_COMPLIANCE_GAPS.md`. In particular, do not
   use manual page dimensions, float-spacing overrides, `[H]`, stretchable or
   negative spacing, or `\clearpage` to force References.
4. The paper must reach the reference boundary naturally through legal content
   selection and float placement.
5. Keep the main paper self-contained; reviewers are not required to read the
   supplement.
6. Preserve anonymous submission metadata and produce clean PDF/log/font
   checks.

Required outputs:

1. Directly replace `manuscript/paper.tex` with the complete rewritten source.
2. Update `manuscript/supplement.tex` only where consistency requires it.
3. Produce `REWRITE_RATIONALE.md` containing:
   - the chosen one-sentence thesis;
   - the complete reviewer-expectation chain;
   - the final section architecture;
   - what you deleted, demoted, promoted, or reordered and why;
   - a final claim-evidence map;
   - strict-rule repairs;
   - remaining scientific risks.
4. Produce `REVIEWER_SIMULATION.md` with three independent reviews: broad
   AAAI, adjacent-area, and expert theory.
5. Produce `CHANGELOG.md`.
6. Rebuild the main and supplementary PDFs and report page count, page-8 first
   line, LaTeX warnings, font status, and metadata status.

You have permission to make radical narrative changes, but not to alter truth.
Do not preserve the current organization out of inertia. Conversely, do not
manufacture novelty through rhetoric. Make the structural theorem, exact
sample-complexity price, arbitrary and fixed-confidence free-disposal
reversals, finite-history component choice, and conditional recovery support
one another in the most convincing order.

Work autonomously. Do not stop at a proposed outline or a review. Complete the
actual rewrite, compile it, audit it, and leave the repository with the final
files requested above.
