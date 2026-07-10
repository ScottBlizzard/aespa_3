# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h12_noise0p08`
Rows: `2500`
High-F/low-I examples: `192`
High-F/high-effect-error examples: `457`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.5845 | 2.1506 | 1.7274 | 0.460 | 1.5661 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.1570 | 2.7738 | 1.7556 | 0.400 | 1.6168 |
| ridge_var_lag12 | 500 | 0.5188 | 2.1143 | 1.7365 | 0.654 | 1.5955 |
| ridge_var_lag4 | 500 | 0.5049 | 2.0264 | 1.6738 | 0.576 | 1.5215 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 0.8791 | 0.9819 | 0.510 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 0.8871 | 0.8871 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.8171 | 0.8821 | 0.550 |
| common_driver | ridge_var_lag4 | 100 | 0.7563 | 0.7566 | 0.410 |
| delayed_effect | mlp_lag12 | 100 | 0.1648 | 0.4463 | 0.170 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.7336 | 2.0978 | 1.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.1308 | 0.8394 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.1534 | 0.5678 | 0.810 |
| proxy_variable | mlp_lag12 | 100 | 0.8764 | 0.8934 | 0.570 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 0.8191 | 0.8191 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.7482 | 0.9391 | 0.730 |
| proxy_variable | ridge_var_lag4 | 100 | 0.7396 | 0.8099 | 0.530 |
| regime_switch | mlp_lag12 | 100 | 0.9066 | 8.1289 | 0.990 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 0.9506 | 8.6703 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8358 | 7.7571 | 0.990 |
| regime_switch | ridge_var_lag4 | 100 | 0.7988 | 7.7874 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0955 | 0.3026 | 0.060 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.3949 | 1.3949 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0620 | 0.1536 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0765 | 0.2104 | 0.130 |
