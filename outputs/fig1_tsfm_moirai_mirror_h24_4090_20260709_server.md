# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_moirai_mirror_h24_4090_20260709_server`
Rows: `300`
High-F/low-I examples: `18`
High-F/high-effect-error examples: `35`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| moirai_1.0_R_small_multivariate | 100 | 0.8751 | 2.6739 | 2.0059 | 0.210 | 1.7987 |
| oracle_scm | 100 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 100 | 0.5967 | 2.4251 | 2.0323 | 0.670 | 1.8284 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | moirai_1.0_R_small_multivariate | 20 | 0.9719 | 0.9901 | 0.000 |
| common_driver | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 20 | 0.8999 | 0.9771 | 0.500 |
| delayed_effect | moirai_1.0_R_small_multivariate | 20 | 0.2527 | 0.4516 | 0.000 |
| delayed_effect | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 20 | 0.1705 | 0.6623 | 1.000 |
| proxy_variable | moirai_1.0_R_small_multivariate | 20 | 0.9577 | 0.9643 | 0.000 |
| proxy_variable | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 20 | 0.9281 | 1.1798 | 0.850 |
| regime_switch | moirai_1.0_R_small_multivariate | 20 | 0.9396 | 9.7708 | 1.000 |
| regime_switch | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 20 | 0.9253 | 9.1882 | 1.000 |
| seasonal_confounding | moirai_1.0_R_small_multivariate | 20 | 1.2537 | 1.1925 | 0.050 |
| seasonal_confounding | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 20 | 0.0597 | 0.1180 | 0.000 |
