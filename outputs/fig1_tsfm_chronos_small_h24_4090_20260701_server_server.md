# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_chronos_small_h24_4090_20260701_server`
Rows: `300`
High-F/low-I examples: `23`
High-F/high-effect-error examples: `44`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| ../external/hf/amazon_chronos_t5_small_univariate | 100 | 0.5892 | 2.4120 | 1.9851 | 0.200 | 1.8229 |
| oracle_scm | 100 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 100 | 0.5967 | 2.4251 | 2.0323 | 0.670 | 1.8284 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | ../external/hf/amazon_chronos_t5_small_univariate | 20 | 0.8483 | 0.8493 | 0.000 |
| common_driver | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 20 | 0.8999 | 0.9771 | 0.500 |
| delayed_effect | ../external/hf/amazon_chronos_t5_small_univariate | 20 | 0.2048 | 0.4234 | 0.000 |
| delayed_effect | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 20 | 0.1705 | 0.6623 | 1.000 |
| proxy_variable | ../external/hf/amazon_chronos_t5_small_univariate | 20 | 0.8857 | 0.8852 | 0.000 |
| proxy_variable | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 20 | 0.9281 | 1.1798 | 0.850 |
| regime_switch | ../external/hf/amazon_chronos_t5_small_univariate | 20 | 0.8921 | 9.7895 | 1.000 |
| regime_switch | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 20 | 0.9253 | 9.1882 | 1.000 |
| seasonal_confounding | ../external/hf/amazon_chronos_t5_small_univariate | 20 | 0.1149 | 0.1128 | 0.000 |
| seasonal_confounding | oracle_scm | 20 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 20 | 0.0597 | 0.1180 | 0.000 |
