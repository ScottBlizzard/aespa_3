# Rewrite Output Contract

## Primary Objective

Maximize the scientific value, reviewer comprehension, and acceptance ceiling
of the existing paper without adding experiments, data, theorems, citations,
or numerical results that are not already supported in this package.

The main paper must read as one unavoidable argument rather than an inventory
of results:

1. establish the hidden assumption behind the value of trusted data;
2. define the operational contract that removes that assumption;
3. show the exact structural boundary;
4. quantify the statistical price;
5. prove the counterintuitive title-level reversal;
6. explain why finite history and disconnected reader geometry require a new
   decision object;
7. present completion-aware persistent release as the principled recovery;
8. use locked numerical evidence only to audit finite signatures of this
   chain;
9. end with precise scope, falsifiers, and implications.

You may choose a better ordering if it is more convincing, but every section
must advance one central causal story.

## Files You Must Produce

1. `manuscript/paper.tex`
   - Rewrite this file directly.
   - A complete replacement is allowed.
   - Preserve theorem truth, evidence, citations, and anonymity.
2. `manuscript/supplement.tex`
   - Change only when needed to maintain statement/proof consistency.
3. `REWRITE_RATIONALE.md`
   - State the chosen one-sentence thesis.
   - Give the reviewer-expectation chain from title to limitations.
   - Explain every major deletion, promotion, demotion, and reorder.
   - Give a final main-text claim-evidence map.
4. `REVIEWER_SIMULATION.md`
   - Simulate one broad AAAI reviewer, one adjacent-area reviewer, and one
     expert theory reviewer.
   - Identify the strongest remaining objection and how the rewrite answers
     it.
5. `CHANGELOG.md`
   - List all changed files and submission-rule repairs.
6. Rebuild `manuscript/paper.pdf` and `manuscript/supplement.pdf`.

## Scientific Non-Negotiables

- No new experiment, data point, theorem, lemma, citation, or empirical claim.
- No invented real-world application.
- No BMT or N77 material.
- Preserve the distinction between proof and finite numerical audit.
- Preserve all visible conditions on the bounded-family characteristic time.
- Preserve the divisible-mass scope of exact KL completion.
- Preserve candidate conditioning and the predictable-Wald assumption in the
  stochastic completion lower bound.
- Preserve the repaired condition that the cached set in conditional
  achievability is the connected component of the reader-safe set containing
  the target block.
- Preserve that components, rational blocks, and valid certificates are
  supplied.
- Preserve that the algorithm gives conditional first-order achievability, not
  an unconditional matching equality.
- Preserve that pathwise reader safety requires an exact certificate.
- Preserve that the expected-query reversal is existential and not a
  prevalence claim.

## Registration Constraint

The abstract-registration deadline has passed. Keep the current title exactly.
Keep the abstract materially consistent with the current registered scientific
content and numerical claims. You may improve clarity and compression, but do
not introduce a new contribution, remove a registered central contribution, or
change the paper's scientific identity. Put any proposed materially different
title or abstract in `REWRITE_RATIONALE.md`, not in the submission source.

## AAAI-27 Format Non-Negotiables

The strict rules in `rules/AAAI_2027_STRICT_SUBMISSION_RULES.md` are
authoritative. In particular:

- at most seven pages of non-reference content;
- pages 8--9 may contain references only;
- no forced page break to manufacture the reference boundary;
- no prohibited package, layout manipulation, negative spacing, or `[H]`
  float;
- exact anonymous AAAI-27 submission preamble and metadata;
- no overfull box, undefined citation/reference, Type 3 font, bookmark,
  hyperlink, annotation, or identifying metadata;
- all critical claims and proof ideas must remain self-contained in the main
  paper because reviewers need not read the supplement.

The rewritten paper must reach the reference boundary naturally through
content selection and legal float placement.

## Writing Standard

- Write for a linear human reviewer.
- The title creates a precise expectation; the abstract answers it.
- The introduction must make the problem important before introducing
  machinery.
- Related Work must establish ownership boundaries, not list papers.
- Every formula must answer a question introduced in prose.
- The title-level reversal must be impossible to miss.
- Do not make the structural theorem look like a trivial order-theory aside:
  explain why the release profile is the correct object and why its boundary
  changes the statistical problem.
- Do not make the method look like generic bisection plus sticky tracking:
  explain why retained counts and evidence jointly choose the component.
- Use the strongest locked numbers where they carry the argument; remove
  numbers that merely demonstrate activity.
- Figures and tables must have explicit argumentative jobs.
- The conclusion must state what changes conceptually: record value belongs to
  the full release contract, not diagnostic information alone.

## Acceptance Gate

Do not declare completion unless:

- the rewritten main paper compiles;
- it has at most seven body pages;
- the first nonempty line after the body is `References`;
- all logs are clean;
- every abstract/introduction claim maps to an authorized proof or locked
  result;
- no strict-rule pattern in `STRICT_COMPLIANCE_GAPS.md` remains;
- the three simulated reviewers can each summarize the same central
  contribution after one linear read.
