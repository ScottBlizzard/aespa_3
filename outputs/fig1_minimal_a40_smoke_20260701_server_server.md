# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_minimal_a40_smoke_20260701_server`
Rows: `40`
High-F/low-I examples: `5`
High-F/high-effect-error examples: `8`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 10 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 10 | 1.2001 | 2.8281 | 1.7140 | 0.200 | 1.6279 |
| ridge_var_lag12 | 10 | 0.6204 | 2.1671 | 1.7231 | 0.600 | 1.5467 |
| ridge_var_lag4 | 10 | 0.6223 | 2.1266 | 1.6460 | 0.500 | 1.5042 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 2 | 0.7750 | 0.7750 | 0.000 |
| common_driver | ridge_var_lag12 | 2 | 1.1004 | 0.9182 | 0.500 |
| common_driver | ridge_var_lag4 | 2 | 0.9237 | 0.9502 | 0.500 |
| delayed_effect | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 2 | 1.6264 | 1.8299 | 0.000 |
| delayed_effect | ridge_var_lag12 | 2 | 0.1250 | 0.6176 | 1.000 |
| delayed_effect | ridge_var_lag4 | 2 | 0.1536 | 0.4269 | 1.000 |
| proxy_variable | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 2 | 1.2300 | 1.2300 | 0.000 |
| proxy_variable | ridge_var_lag12 | 2 | 0.8354 | 1.2942 | 0.500 |
| proxy_variable | ridge_var_lag4 | 2 | 1.0165 | 1.0924 | 0.000 |
| regime_switch | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 2 | 1.1770 | 9.1134 | 1.000 |
| regime_switch | ridge_var_lag12 | 2 | 0.9870 | 7.8941 | 1.000 |
| regime_switch | ridge_var_lag4 | 2 | 0.9420 | 7.9970 | 1.000 |
| seasonal_confounding | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 2 | 1.1922 | 1.1922 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 2 | 0.0545 | 0.1116 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 2 | 0.0758 | 0.1665 | 0.000 |
