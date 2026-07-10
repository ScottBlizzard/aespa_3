# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_minimal_local_fast`
Rows: `60`
High-F/low-I examples: `0`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 15 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 15 | 1.2729 | 3.0205 | 1.8971 | 0.200 | 1.7476 |
| ridge_var_lag12 | 15 | 0.6377 | 2.3345 | 1.8948 | 0.533 | 1.6968 |
| ridge_var_lag4 | 15 | 0.6050 | 2.2861 | 1.8630 | 0.533 | 1.6810 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 3 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 3 | 1.3431 | 1.3431 | 0.000 |
| common_driver | ridge_var_lag12 | 3 | 1.0321 | 0.8971 | 0.333 |
| common_driver | ridge_var_lag4 | 3 | 0.8742 | 0.8672 | 0.333 |
| delayed_effect | oracle_scm | 3 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 3 | 1.6596 | 1.8648 | 0.000 |
| delayed_effect | ridge_var_lag12 | 3 | 0.1370 | 0.6287 | 1.000 |
| delayed_effect | ridge_var_lag4 | 3 | 0.1413 | 0.4672 | 1.000 |
| proxy_variable | oracle_scm | 3 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 3 | 1.0613 | 1.0613 | 0.000 |
| proxy_variable | ridge_var_lag12 | 3 | 1.0198 | 1.2968 | 0.333 |
| proxy_variable | ridge_var_lag4 | 3 | 1.0007 | 1.1329 | 0.333 |
| regime_switch | oracle_scm | 3 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 3 | 1.1099 | 9.6429 | 1.000 |
| regime_switch | ridge_var_lag12 | 3 | 0.9384 | 8.7421 | 1.000 |
| regime_switch | ridge_var_lag4 | 3 | 0.9330 | 8.7949 | 1.000 |
| seasonal_confounding | oracle_scm | 3 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 3 | 1.1905 | 1.1905 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 3 | 0.0613 | 0.1079 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 3 | 0.0760 | 0.1681 | 0.000 |
