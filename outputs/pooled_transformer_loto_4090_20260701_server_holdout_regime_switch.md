# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_4090_20260701_server_holdout_regime_switch`
Rows: `300`
High-F/low-I examples: `52`
High-F/high-effect-error examples: `49`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 60 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 60 | 1.0202 | 9.6633 | 9.4676 | 1.000 | 8.6431 |
| pooled_transformer_probe_gated | 60 | 1.0202 | 9.8862 | 9.6968 | 1.000 | 8.8660 |
| pooled_transformer_probe_ridge | 60 | 1.0202 | 9.8833 | 9.6942 | 1.000 | 8.8631 |
| ridge_var_lag12 | 60 | 0.9979 | 9.3820 | 9.1047 | 1.000 | 8.3840 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 1.0202 | 9.6633 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 1.0202 | 9.8862 | 1.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 1.0202 | 9.8833 | 1.000 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 9.3820 | 1.000 |
