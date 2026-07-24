# Current Strict-Rule Compliance Gaps

Date: 2026-07-24

The current baseline PDF is visually clean and has seven body pages with
References starting on page 8. However, the current source reaches that layout
using commands and float choices prohibited or flagged by the newly assembled
AAAI-27 strict rules. A rewrite must fix these issues rather than inherit them.

## Current Source Risks

In `manuscript/paper.tex`:

1. `\setlength{\pdfpagewidth}{8.5in}` and
   `\setlength{\pdfpageheight}{11in}` manually set page dimensions.
2. `\setlength{\@fptop}{0pt}` and `\setlength{\@dblfptop}{0pt}` modify float
   spacing.
3. Two tables and the algorithm use `[H]` forced placement.
4. `\vspace{0pt plus 2\baselineskip}` manipulates vertical layout.
5. `\clearpage` forces References to begin on page 8.
6. The preamble and anonymous author block should be normalized against the
   current official AAAI-27 anonymous template.
7. `microtype` must be retained only if the current Author Kit permits it and
   it does not alter prohibited presentation behavior.

## Required Repairs

- Remove all manual page-size and float-spacing assignments.
- Replace every `[H]` with legal AAAI float placement and let LaTeX place
  floats naturally.
- Remove the stretchable `\vspace`.
- Remove `\clearpage`; reach the reference boundary by editing content and
  float placement legally.
- Keep the official page geometry, font size, line spacing, captions, and
  bibliography style unchanged.
- Recompile from a clean auxiliary state.
- Verify seven non-reference pages, References-only pages thereafter, clean
  logs, embedded non-Type-3 fonts, and no identifying PDF metadata.

## Scientific Constraint During Repair

Do not solve page pressure by:

- shrinking body text or line spacing;
- moving a critical assumption, proof idea, negative result, or main
  comparison exclusively to the supplement;
- deleting the title-level expected-query reversal;
- weakening the exact structural theorem into a one-way sufficient condition;
- hiding the supplied-component/certificate limitations;
- inventing an application or adding N77 material.

Legal page reduction must come from stronger narrative selection, removal of
duplication, and better organization.
