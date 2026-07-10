# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_chronos_batch_smoke_4090_server`
Rows: `30`
High-F/low-I examples: `5`
High-F/high-effect-error examples: `4`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.6823 | 2.2250 | 1.7525 | 0.200 | 1.5427 |
| oracle_scm | 10 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 10 | 0.6204 | 2.1671 | 1.7231 | 0.600 | 1.5467 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | ../external/hf/amazon_chronos_t5_tiny_univariate | 2 | 0.9287 | 0.9477 | 0.000 |
| common_driver | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 2 | 1.1004 | 0.9182 | 0.500 |
| delayed_effect | ../external/hf/amazon_chronos_t5_tiny_univariate | 2 | 0.3498 | 0.5295 | 0.000 |
| delayed_effect | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 2 | 0.1250 | 0.6176 | 1.000 |
| proxy_variable | ../external/hf/amazon_chronos_t5_tiny_univariate | 2 | 0.8508 | 0.7732 | 0.000 |
| proxy_variable | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 2 | 0.8354 | 1.2942 | 0.500 |
| regime_switch | ../external/hf/amazon_chronos_t5_tiny_univariate | 2 | 1.1521 | 8.7510 | 1.000 |
| regime_switch | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 2 | 0.9870 | 7.8941 | 1.000 |
| seasonal_confounding | ../external/hf/amazon_chronos_t5_tiny_univariate | 2 | 0.1299 | 0.1235 | 0.000 |
| seasonal_confounding | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 2 | 0.0545 | 0.1116 | 0.000 |
