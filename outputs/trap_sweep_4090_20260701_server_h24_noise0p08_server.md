# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h24_noise0p08`
Rows: `2500`
High-F/low-I examples: `156`
High-F/high-effect-error examples: `465`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.6452 | 2.4446 | 2.0124 | 0.498 | 1.7995 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2161 | 2.9665 | 1.9543 | 0.200 | 1.7504 |
| ridge_var_lag12 | 500 | 0.5802 | 2.4200 | 1.9996 | 0.630 | 1.8398 |
| ridge_var_lag4 | 500 | 0.5748 | 2.3537 | 1.9290 | 0.514 | 1.7789 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.0167 | 1.1202 | 0.690 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.0665 | 1.0665 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9158 | 1.0181 | 0.460 |
| common_driver | ridge_var_lag4 | 100 | 0.8985 | 0.9248 | 0.240 |
| delayed_effect | mlp_lag12 | 100 | 0.1917 | 0.3790 | 0.240 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6448 | 1.8504 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.1634 | 0.6788 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.1720 | 0.4668 | 0.990 |
| proxy_variable | mlp_lag12 | 100 | 0.9607 | 0.9821 | 0.560 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.0599 | 1.0599 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.8609 | 1.0057 | 0.690 |
| proxy_variable | ridge_var_lag4 | 100 | 0.8491 | 0.8943 | 0.340 |
| regime_switch | mlp_lag12 | 100 | 0.9600 | 9.4559 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.1367 | 9.6832 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8977 | 9.2754 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.8770 | 9.2766 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0969 | 0.2860 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1726 | 1.1726 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0631 | 0.1220 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0774 | 0.2058 | 0.000 |
