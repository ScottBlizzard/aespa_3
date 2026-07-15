# AAAI_3 Papers

This folder is the literature base for the AAAI_3 rewrite:

```text
A Forecast Is Not an Intervention:
Active Causal Stress-Testing of Time-Series Foundation Models
```

The papers are organized as both foundations and opponents.

## Files

| Path | Purpose |
|---|---|
| `paper_index.csv` | Structured paper list with role, threat level, URL, and local PDF when available. |
| `literature_review.md` | Reviewer-facing map: what each literature line owns and what AAAI_3 can still own. |
| `references.bib` | Working BibTeX file for future manuscript drafting. |
| `pdfs/` | Downloaded open-access PDFs when accessible. |
| `pdf_manifest_extra.csv` | Download status for PDFs attempted after the first batch. |
| `n60/` | Closest work for reader-conditioned reuse cost, F-design, adaptive risk, and Pareto collisions. |

## Current Positioning

The direct competitor line is not only temporal causal discovery. The sharpest opponents are:

```text
CausalTimePrior
Large Causal Models for Temporal Causal Discovery
TECDI / RealTCD
Chronos / TimesFM / Moirai / MOMENT as audited TSFM backbones
```

The intended gap is:

```text
Existing work builds forecasters or causal discovery models.
AAAI_3 audits whether forecasting foundation models support intervention claims.
```
