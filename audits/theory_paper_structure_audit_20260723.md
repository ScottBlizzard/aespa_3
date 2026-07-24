# Theory-paper structure audit

Date: 2026-07-23

## Decision

Use a theory-first AAAI structure that still exposes conventional reviewer
landmarks:

1. Introduction
2. Related Work
3. Problem Formulation
4. Information Limits and Reader Geometry
5. Completion-Aware Persistent Release
6. Numerical Experiments
7. Discussion and Limitations

The information-limit section precedes the method because the method requires
the reader-induced component geometry established there. This is a deliberate
lower-bound/mechanism-then-recovery order, not an omitted Method section.

## Writing-skill findings

- One section should have one reviewer-facing job.
- A Method section needs an execution-order overview before technical details.
- Related Work should expose ownership boundaries before the formulation.
- Experiments should be organized by claims rather than run chronology.
- Every main claim must map to a theorem, exact calculation, or locked
  numerical result.

## AAAI comparison

The closest sampled AAAI fixed-confidence BAI paper uses:

`Introduction/Related Works -> Background and Preliminaries -> Problem
Complexity and Algorithm -> Main Theoretical Results -> Numerical Experiments
-> Conclusion`.

Our labels now expose the same navigation while retaining the dependency order
specific to mandatory reuse.

Primary examples:

- https://ojs.aaai.org/index.php/AAAI/article/view/39189
- https://ojs.aaai.org/index.php/AAAI/article/view/39063
- https://ojs.aaai.org/index.php/AAAI/article/view/35432
- https://ojs.aaai.org/index.php/AAAI/article/view/29117

## Hard locks

- No theorem, assumption, numerical result, or citation is removed.
- `References` remains the first content on page 8.
- The supplement remains seven pages.
- N74--N76 remain frozen.
