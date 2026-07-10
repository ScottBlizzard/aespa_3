# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_moirai_mirror_h24_40seed_4090_20260709_server`
Rows: `600`
High-F/low-I examples: `39`
High-F/high-effect-error examples: `70`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| moirai_1.0_R_small_multivariate | 200 | 0.8731 | 2.6826 | 1.9864 | 0.200 | 1.8095 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 | 1.8195 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | moirai_1.0_R_small_multivariate | 40 | 1.0026 | 1.0129 | 0.000 |
| common_driver | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 40 | 0.9520 | 1.0103 | 0.475 |
| delayed_effect | moirai_1.0_R_small_multivariate | 40 | 0.2408 | 0.4425 | 0.000 |
| delayed_effect | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 40 | 0.1703 | 0.6673 | 1.000 |
| proxy_variable | moirai_1.0_R_small_multivariate | 40 | 0.9405 | 0.9346 | 0.000 |
| proxy_variable | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 40 | 0.9269 | 1.0741 | 0.800 |
| regime_switch | moirai_1.0_R_small_multivariate | 40 | 0.9382 | 9.8258 | 1.000 |
| regime_switch | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 40 | 0.8949 | 9.2330 | 1.000 |
| seasonal_confounding | moirai_1.0_R_small_multivariate | 40 | 1.2436 | 1.1972 | 0.000 |
| seasonal_confounding | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 40 | 0.0612 | 0.1182 | 0.000 |
