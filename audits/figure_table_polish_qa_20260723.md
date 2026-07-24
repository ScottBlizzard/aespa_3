# Figure and Table Polish QA

Date: 2026-07-23

## Evidence logic

- Figure 1 makes the policy-class distinction visible: mandatory reuse sends
  every paired correction to the declared reader, whereas split use adds a
  post-response gate.
- Figure 2 separates the exact information tax from finite stopping and
  terminal-safety evidence.
- Figure 3 shows why disconnected reader-safe components make completion
  history and boundary dependent.
- Table 1 positions the restriction against adjacent literatures.
- Table 2 gives one locked quantitative result for each paper-level claim.

## Changes

- Figure 1 now owns the policy-inclusion conclusion in a dedicated box instead
  of leaving it as floating text.
- Figure 2 moves the four-policy legend outside the data panels, adds the
  missing panel-c policy legend, and offsets regime and ratio annotations from
  curves and reference lines.
- Figure 3 offsets endpoint, threshold, crossover, and terminal-ratio labels
  from curves, axes, and one another.
- Table 1 uses concise column names and explicitly defines the dash entries.
- Table 2 uses a two-column claim/result layout so inequalities and safety
  counts remain unbroken at column width.
- The finite-safety paragraph reports Wilson intervals symmetrically for the
  guarded and no-margin policies.

## Export and manuscript QA

- Python is the sole plotting backend.
- Canonical exports include editable SVG/PDF, PNG preview, and 600-dpi TIFF.
- Paper PDFs are byte-identical to their canonical generated PDFs.
- Native-resolution PNG inspection found no text/curve, text/axis, legend/data,
  or label/label overlap.
- In-manuscript inspection covered pages 2, 4, 6, and 7 at 170 dpi.
- Main paper: 8 US-Letter pages; `References` begins page 8.
- Supplement: 7 US-Letter pages.
- Main and supplement LaTeX logs contain zero warnings, overfull boxes,
  underfull boxes, or undefined references.

## Verification

```text
PASS_N67_MANUSCRIPT_AUDIT
PASS_N74_MANUSCRIPT_AUDIT
PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY_AUDIT
202 passed, 5 skipped
```

QA renders are in `analysis/qa_figure_table_polish_20260723/`.
