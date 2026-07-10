# AAAI_3: A Forecast Is Not an Intervention

This repository is the working directory for the AAAI_3 project:

```text
A Forecast Is Not an Intervention:
Active Causal Stress-Testing of Time-Series Foundation Models
```

The current thesis is:

```text
Forecasting accuracy is not intervention competence. A time-series foundation
model can forecast observational trajectories accurately while making false
intervention claims under do-queries.
```

## Start Here

Read these files in order:

```text
idea_blueprint.md
papers/literature_review.md
NEXT_STEPS.md
EXPERIMENT_MANUAL.md
experiment_report.md
analysis/claim_evidence_map.md
analysis/adversarial_review.md
```

## File Map

| Path | Purpose |
|---|---|
| `idea_blueprint.md` | Main upgraded blueprint and paper identity. |
| `papers/` | Literature base, opponents, foundations, PDFs, BibTeX. |
| `EXPERIMENT_MANUAL.md` | Local/server workflow, run rules, official-number policy. |
| `EXPERIMENT_FIX_PLAN.md` | Failure triage and pivot rules. |
| `NEXT_STEPS.md` | Only unfinished work. Completed evidence moves to `experiment_report.md`. |
| `experiment_report.md` | Canonical evidence ledger. Paper numbers must come from here or listed assets. |
| `theory_proofs.md` | Definitions, toy separations, theorem sketches, evidence status. |
| `analysis/` | Claim maps, adversarial review, reproduction log, paper assets. |
| `src/` | Experiment code under development. |
| `scripts/` | Launch/summarization scripts. |
| `configs/` | Frozen experiment configs. |
| `outputs/` | Local smoke outputs and downloaded server outputs. |

## Working Rule

Local Windows work is for code, analysis, writing, and smoke tests. Official
experiment numbers must come from server outputs named `*_server.json` or
`*_server.md`, then be recorded in `experiment_report.md`.

The first hard gate is Figure 1:

```text
low ForecastError + high InterventionError
```

If the forecast-intervention gap is not visible on the minimal benchmark, stop
and redesign the causal traps before adding more machinery.
