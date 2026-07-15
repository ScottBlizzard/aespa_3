# N56 Cross-Family Residual Attainability

Status: **PIVOT_REPRESENTATION**

This is a viewed N53 retrospective diagnosis. It is not fresh evidence and does not authorize N54 or a prospective N56 run.

Each generator family is evaluated using a source ExtraTrees model trained on the other three development families. The fixed residual reader uses three PCA components plus an intercept and ridge alpha 1.0. Generator identity is used only to construct leave-one-family-out splits.

## RESCOMP

| Source | False risk | Mean worst-family risk | Effect MAE | Trajectory RMSE |
|---|---:|---:|---:|---:|
| development_crossfit_residual_ridge | 0.864 | 1.000 | 118776.148 | 891296.159 |
| full_pool_global_median_oracle | 0.159 | 0.417 | 2.331 | 205272.416 |
| full_pool_residual_ridge_oracle | 0.156 | 0.406 | 5.298 | 205272.583 |
| source_lofo | 0.851 | 1.000 | 23.693 | 205279.821 |

```json
{
  "all_finite": true,
  "dimension_fits_budget_5": true,
  "full_label_residual_not_worse": true,
  "oracle_minus_source_effect_mae": -18.394586751456483,
  "oracle_minus_source_false_claim_rate": -0.6942857142857144,
  "oracle_minus_source_worst_family_false_claim_rate": -0.5942857142857142,
  "pass": false,
  "residual_design_dimension": 4,
  "source_false_claim_rate": 0.8507142857142859,
  "source_false_claim_rate_le_0.15": false,
  "source_mean_worst_family_false_claim_rate": 1.0,
  "source_mean_worst_family_false_claim_rate_le_0.35": false
}
```

## VAR

| Source | False risk | Mean worst-family risk | Effect MAE | Trajectory RMSE |
|---|---:|---:|---:|---:|
| development_crossfit_residual_ridge | 0.924 | 1.000 | 212670436956.760 | 806016112939.944 |
| full_pool_global_median_oracle | 0.260 | 0.704 | 3.418 | 219973051.731 |
| full_pool_residual_ridge_oracle | 0.224 | 0.664 | 4.276 | 219973052.674 |
| source_lofo | 0.884 | 1.000 | 24.846 | 219973051.878 |

```json
{
  "all_finite": true,
  "dimension_fits_budget_5": true,
  "full_label_residual_not_worse": true,
  "oracle_minus_source_effect_mae": -20.56951040355313,
  "oracle_minus_source_false_claim_rate": -0.6599999999999999,
  "oracle_minus_source_worst_family_false_claim_rate": -0.33599999999999997,
  "pass": false,
  "residual_design_dimension": 4,
  "source_false_claim_rate": 0.884,
  "source_false_claim_rate_le_0.15": false,
  "source_mean_worst_family_false_claim_rate": 1.0,
  "source_mean_worst_family_false_claim_rate_le_0.35": false
}
```

## Decision Rule

A failure stops acquisition work. The representation must change before any honest-anchor selector is implemented; no residual dimension or source-model sweep is permitted on these outcomes.
