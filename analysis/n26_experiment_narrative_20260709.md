# N26 Experiment Narrative and Figure/Table Presentation Audit

Date: 2026-07-09

## Goal

Make the experimental section read like a linear reviewer proof rather than a
result inventory, while keeping the AAAI page constraint intact.

## Story Contract

Main line:

```text
Forecasting accuracy is not intervention fidelity.
```

Reviewer reading order now enforced in the paper:

```text
RQ1: Does forecast accuracy imply intervention fidelity?
RQ2: Can active stress testing find false claims?
RQ3: Can limited intervention labels repair claims?
RQ4: Where does repair fail?
RQ5: What do the external scenario and graph baselines support?
```

This order separates three claims that should not be blurred:

```text
Exposure: ACST is useful for finding unsupported do-claims.
Repair: calibrated gated probes can reduce false do-claims in scoped settings.
Boundary: repair is not invariant across mechanisms, amplitudes, dimensions, or external selectors.
```

## Figure and Table Decisions

Core table:

```text
Changed from a compressed single-column table to a full-width table.
Added regime-switch hard-trap columns: Reg. Do and Reg. False.
Kept average forecast/do/effect/false metrics for global orientation.
Bolded the 1.000 regime-switch false-claim failures for direct Ridge VAR,
pooled Transformer, Chronos, and Moirai.
```

Figure 2:

```text
Caption now states that exposure and repair answer different audit questions.
Panel A is framed as selected false-claim exposure.
Panel B is framed as held-out false-claim reduction after labels are collected.
```

Figure 3:

```text
Caption now states the boundary interpretation directly.
The figure is not presented as a hidden success; each panel names a failure mode.
```

Secondary tables:

```text
Table 2 is placed near the RQ3/RQ4 text block and no longer floats to the paper end.
Tables 3-5 remain compact but readable on page 6, supporting repair boundary,
external scenario, and graph-evidence claims without taking over the main line.
```

## Claim-Evidence Alignment

```text
Forecast/intervention separation:
  Table 1 average metrics plus Reg. Do/Reg. False columns.

Active exposure:
  Figure 2A and ACST/ACST-diverse budget paragraph.

Repair:
  Figure 2B, Table 2, and RQ3 text.

Repair boundaries:
  Figure 3, Table 3, dimensional/amplitude/EpiCF boundary text.

External and graph evidence:
  Table 4 and Table 5, explicitly scoped as scenario sanity and graph-recovery evidence,
  not real same-history intervention validation.
```

## QA

```text
pdflatex aaai2027/paper.tex completed successfully.
aaai2027/paper.pdf has 8 pages.
Page 8 first extracted line: References.
Log scan found no unresolved citations, rerun warnings, labels, or overfull boxes.
Rendered pages 5-8 and visually inspected core table, Figure 2, Figure 3, and References.
```
