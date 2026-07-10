# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_smoke_local`
Rows: `5`
High-F/low-I examples: `0`
High-F/high-effect-error examples: `2`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 1 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 1 | 1.2500 | 1.4743 | 0.2007 | 0.000 | 0.2243 |
| pooled_transformer_probe_gated | 1 | 1.2500 | 1.4539 | 0.1439 | 0.000 | 0.2039 |
| pooled_transformer_probe_ridge | 1 | 1.2500 | 1.4539 | 0.1439 | 0.000 | 0.2039 |
| ridge_var_lag12 | 1 | 0.1610 | 0.6510 | 0.3229 | 1.000 | 0.4900 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| delayed_effect | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 1 | 1.2500 | 1.4743 | 0.000 |
| delayed_effect | pooled_transformer_probe_gated | 1 | 1.2500 | 1.4539 | 0.000 |
| delayed_effect | pooled_transformer_probe_ridge | 1 | 1.2500 | 1.4539 | 0.000 |
| delayed_effect | ridge_var_lag12 | 1 | 0.1610 | 0.6510 | 1.000 |
