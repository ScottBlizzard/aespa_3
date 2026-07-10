# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h24_noise0p04`
Rows: `2500`
High-F/low-I examples: `183`
High-F/high-effect-error examples: `474`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.6226 | 4.5208 | 4.1020 | 0.454 | 3.8982 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2201 | 5.0450 | 4.0344 | 0.200 | 3.8250 |
| ridge_var_lag12 | 500 | 0.5577 | 4.4796 | 4.0796 | 0.630 | 3.9219 |
| ridge_var_lag4 | 500 | 0.5538 | 4.4933 | 4.0520 | 0.548 | 3.9395 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.0168 | 1.1207 | 0.690 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.0665 | 1.0665 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9158 | 1.0181 | 0.460 |
| common_driver | ridge_var_lag4 | 100 | 0.8985 | 0.9248 | 0.240 |
| delayed_effect | mlp_lag12 | 100 | 0.1092 | 0.4182 | 0.020 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6652 | 1.8724 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.0826 | 0.6655 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.0866 | 0.5752 | 1.000 |
| proxy_variable | mlp_lag12 | 100 | 0.9607 | 0.9821 | 0.560 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.0599 | 1.0599 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.8609 | 1.0057 | 0.690 |
| proxy_variable | ridge_var_lag4 | 100 | 0.8491 | 0.8943 | 0.340 |
| regime_switch | mlp_lag12 | 100 | 0.9600 | 19.7977 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.1367 | 20.0543 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8977 | 19.5998 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.8770 | 19.6032 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0665 | 0.2853 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1720 | 1.1720 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0316 | 0.1089 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0581 | 0.4693 | 0.160 |
