# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_4090_20260701_server_holdout_proxy_variable`
Rows: `300`
High-F/low-I examples: `17`
High-F/high-effect-error examples: `51`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 60 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 60 | 0.8485 | 0.8333 | 0.1212 | 0.183 | -0.0152 |
| pooled_transformer_probe_gated | 60 | 0.8485 | 0.8489 | 0.0010 | 0.000 | 0.0004 |
| pooled_transformer_probe_ridge | 60 | 0.8485 | 1.9885 | 1.0649 | 0.833 | 1.1400 |
| ridge_var_lag12 | 60 | 0.8775 | 1.0222 | 0.3027 | 0.600 | 0.1447 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8485 | 0.8333 | 0.183 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8485 | 0.8489 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8485 | 1.9885 | 0.833 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 1.0222 | 0.600 |
