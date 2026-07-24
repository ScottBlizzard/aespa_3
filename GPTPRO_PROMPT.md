# GPT Pro Prompt

The full self-contained prompt is reproduced here for provenance. Paste the
text below directly into GPT Pro; it already includes the exact GitHub
repository and required branch.

---

You are the principal author and the most demanding internal reviewer of an
AAAI-27 theory-and-algorithm paper. Treat this repository as completely new:
you have never seen this project, its earlier drafts, or any prior discussion.

Use only the following GitHub branch as the project source:

https://github.com/ScottBlizzard/aespa_3/tree/codex/gptpro-max-rewrite-20260724

Repository:
`https://github.com/ScottBlizzard/aespa_3.git`

Required branch:
`codex/gptpro-max-rewrite-20260724`

Do not read from, write to, merge into, or base your work on `main` or any
other branch. If your environment clones the repository without selecting the
required branch, explicitly check out
`codex/gptpro-max-rewrite-20260724` before reading any project material.

Your task is to perform the strongest possible end-to-end reconstruction of
the paper using only the theory, locked experiments, figures, literature, and
rules in this branch. This is not a request for cosmetic polishing. You may
rewrite the proposed `manuscript/paper.tex` from the first sentence to the
last, reorder sections and theorem presentation, replace transitions, redesign
the contribution framing, remove weak material, promote underused strong
evidence, and revise figures/tables/captions when existing assets support the
change. The goal is to make the existing work achieve its maximum defensible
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
   place any materially different title/abstract proposal in the analysis
   section of the single deliverable, not in the proposed submission source.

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

Single-output requirement:

Create exactly one final deliverable named `GPTPRO_MAX_REWRITE.md`. Do not
modify, create, or commit any other repository file. You may use temporary
scratch files for compilation or analysis, but remove them before finishing so
that the final repository diff contains only this Markdown document.

`GPTPRO_MAX_REWRITE.md` must contain, in this order:

1. `Final Thesis and Story`
   - the chosen one-sentence thesis;
   - the complete linear reviewer-expectation chain;
   - the final section architecture;
   - what should be deleted, demoted, promoted, or reordered and why.
2. `Complete Replacement for manuscript/paper.tex`
   - one fenced `latex` block containing the entire proposed, compilable
     `paper.tex`, from `\documentclass` through `\end{document}`;
   - no placeholders, omitted sections, ellipses, or patch notation.
3. `Supplement Consistency Actions`
   - only the exact changes required in `supplement.tex`, written as
     unambiguous replacement instructions or a complete replacement block if
     extensive changes are essential.
4. `Final Claim-Evidence and Novelty Audit`
   - map every abstract/introduction contribution claim to an authorized
     theorem, locked result, figure, or table;
   - distinguish proof, construction, and finite numerical audit;
   - state the ownership boundary against the closest neighboring areas.
5. `Strict AAAI-27 Compliance Audit`
   - explain how every issue in `STRICT_COMPLIANCE_GAPS.md` is removed;
   - report temporary compilation results, page count, page-8 first line,
     LaTeX warnings, font status, and metadata status when tools permit;
   - otherwise state exactly which checks remain to be run after extracting
     the proposed source.
6. `Three Reviewer Simulations`
   - independent broad-AAAI, adjacent-area, and expert-theory reviews;
   - numeric score, confidence, strengths, weaknesses, likely rebuttals, and
     the strongest remaining rejection risk for each.
7. `Implementation Checklist`
   - a concise, deterministic checklist for replacing the local source and
     verifying the final submission.

You have permission to make radical narrative changes, but not to alter truth.
Do not preserve the current organization out of inertia. Conversely, do not
manufacture novelty through rhetoric. Make the structural theorem, exact
sample-complexity price, arbitrary and fixed-confidence free-disposal
reversals, finite-history component choice, and conditional recovery support
one another in the most convincing order.

Work autonomously. Do not stop at a proposed outline or a review. Complete the
full replacement source and all requested audits inside the one Markdown
deliverable. The final repository diff must contain only
`GPTPRO_MAX_REWRITE.md`.
