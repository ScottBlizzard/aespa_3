# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_chronos_tiny_4090_20260701_server`
Rows: `150`
High-F/low-I examples: `14`
High-F/high-effect-error examples: `23`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| ../external/hf/amazon_chronos_t5_tiny_univariate | 50 | 0.5822 | 2.3182 | 1.9272 | 0.380 | 1.7361 |
| oracle_scm | 50 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 50 | 0.5498 | 2.2105 | 1.8694 | 0.660 | 1.6607 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.7991 | 0.7916 | 0.000 |
| common_driver | oracle_scm | 10 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 10 | 0.8198 | 0.8790 | 0.500 |
| delayed_effect | ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.2418 | 0.6758 | 0.800 |
| delayed_effect | oracle_scm | 10 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 10 | 0.1135 | 0.7743 | 1.000 |
| proxy_variable | ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.9109 | 0.9447 | 0.100 |
| proxy_variable | oracle_scm | 10 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 10 | 0.8869 | 1.1651 | 0.800 |
| regime_switch | ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.8550 | 9.0727 | 1.000 |
| regime_switch | oracle_scm | 10 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 10 | 0.8665 | 8.0987 | 1.000 |
| seasonal_confounding | ../external/hf/amazon_chronos_t5_tiny_univariate | 10 | 0.1040 | 0.1064 | 0.000 |
| seasonal_confounding | oracle_scm | 10 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 10 | 0.0622 | 0.1354 | 0.000 |
