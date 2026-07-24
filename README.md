# GPT Pro Maximum-Value Paper Rewrite Package

This branch is a clean, self-contained package for rewriting the AAAI-27
submission:

> **When an Informative Record Delays Release: Free-Disposal Failure under
> Mandatory Reuse**

The requested task is not a cosmetic polish. It is a full narrative
reconstruction of the seven-page main paper using only the existing theory,
locked experiments, figures, and literature. No new experiment or unsupported
claim is allowed.

## Required Reading Order

Read these files in order before producing the deliverable:

1. `GPTPRO_PROMPT.md`
2. `REWRITE_OUTPUT_CONTRACT.md`
3. `rules/AAAI_2027_STRICT_SUBMISSION_RULES.md`
4. `STRICT_COMPLIANCE_GAPS.md`
5. `EVIDENCE_AND_CLAIM_LEDGER.md`
6. `manuscript/paper.tex`
7. `manuscript/supplement.tex`
8. `audits/submission_proof_audit_20260724.md`
9. `audits/claim_evidence_strict_audit_20260723.md`
10. `audits/linear_reviewer_story_audit_20260723.md`
11. `audits/theory_ceiling_upgrade_20260723.md`
12. the remaining `audits/`, `evidence/`, and `literature/` files as needed

## Authority Order

When historical materials disagree:

1. `rules/AAAI_2027_STRICT_SUBMISSION_RULES.md` controls submission format.
2. Current `manuscript/paper.tex` and `manuscript/supplement.tex` control
   theorem statements and notation.
3. `audits/submission_proof_audit_20260724.md` controls the repaired
   connected-component assumption.
4. `EVIDENCE_AND_CLAIM_LEDGER.md` controls authorized claims and numbers.
5. Older audits are diagnostic history only. They may contain superseded
   theorem/proposition numbers.

## Explicit Exclusions

- Do not add new experiments or request new data.
- Do not mention BMT, N77, VIC-1911, CAR-NK, HCQ-Par-4, or the failed public
  task search in the manuscript.
- Do not turn the work into a benchmark paper.
- Do not claim prevalence, generic component discovery, generic certificate
  construction, or a general stochastic equality for KL completion.
- Do not preserve a current sentence, theorem order, table, or figure merely
  because it already exists. Preserve only what best serves the strongest
  defensible story.

## Package Layout

- `manuscript/`: current editable LaTeX, figures, bibliography, and rendered
  baseline PDFs.
- `rules/`: current AAAI-27 rules and official local templates.
- `audits/`: proof, claim, narrative, layout, and reviewer audits.
- `evidence/`: locked N65--N76 results, theory notes, source modules, and
  reproducibility scripts relevant to the current paper.
- `literature/`: reference index, bibliography, and collision/ownership
  audits.

The only final output must be `GPTPRO_MAX_REWRITE.md`. It must contain the
complete proposed replacement for `manuscript/paper.tex` in a fenced `latex`
block together with the rationale, audits, reviewer simulations, and
implementation checklist required by `REWRITE_OUTPUT_CONTRACT.md`. No other
tracked file may be modified.
