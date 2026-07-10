# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_chronos_small_h24_s5_4090_20260701_server`
Rows: `600`
High-F/low-I examples: `53`
High-F/high-effect-error examples: `86`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| ../external/hf/amazon_chronos_t5_small_univariate | 200 | 0.6159 | 2.4392 | 1.9901 | 0.225 | 1.8233 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 | 1.8195 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | ../external/hf/amazon_chronos_t5_small_univariate | 40 | 0.9364 | 0.9369 | 0.050 |
| common_driver | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 40 | 0.9520 | 1.0103 | 0.475 |
| delayed_effect | ../external/hf/amazon_chronos_t5_small_univariate | 40 | 0.2179 | 0.4346 | 0.000 |
| delayed_effect | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 40 | 0.1703 | 0.6673 | 1.000 |
| proxy_variable | ../external/hf/amazon_chronos_t5_small_univariate | 40 | 0.8807 | 0.8706 | 0.075 |
| proxy_variable | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 40 | 0.9269 | 1.0741 | 0.800 |
| regime_switch | ../external/hf/amazon_chronos_t5_small_univariate | 40 | 0.9283 | 9.8403 | 1.000 |
| regime_switch | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 40 | 0.8949 | 9.2330 | 1.000 |
| seasonal_confounding | ../external/hf/amazon_chronos_t5_small_univariate | 40 | 0.1162 | 0.1138 | 0.000 |
| seasonal_confounding | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 40 | 0.0612 | 0.1182 | 0.000 |
