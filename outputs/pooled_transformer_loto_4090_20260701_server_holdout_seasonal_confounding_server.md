# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_4090_20260701_server_holdout_seasonal_confounding`
Rows: `300`
High-F/low-I examples: `6`
High-F/high-effect-error examples: `36`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 60 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 60 | 1.1140 | 1.1503 | 0.1007 | 0.067 | 0.0363 |
| pooled_transformer_probe_gated | 60 | 1.1140 | 1.1140 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_probe_ridge | 60 | 1.1140 | 1.9445 | 1.1080 | 1.000 | 0.8305 |
| ridge_var_lag12 | 60 | 0.0630 | 0.1224 | 0.0276 | 0.000 | 0.0594 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 1.1140 | 1.1503 | 0.067 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 1.1140 | 1.1140 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 1.1140 | 1.9445 | 1.000 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.1224 | 0.000 |
