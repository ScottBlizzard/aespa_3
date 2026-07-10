# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h48_noise0p12`
Rows: `2500`
High-F/low-I examples: `136`
High-F/high-effect-error examples: `458`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.7500 | 1.9240 | 1.4141 | 0.392 | 1.1740 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2910 | 2.3945 | 1.3450 | 0.200 | 1.1035 |
| ridge_var_lag12 | 500 | 0.6482 | 1.8598 | 1.3728 | 0.484 | 1.2116 |
| ridge_var_lag4 | 500 | 0.6446 | 1.8123 | 1.3276 | 0.292 | 1.1677 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.2015 | 1.1811 | 0.520 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.1935 | 1.1935 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9821 | 1.0491 | 0.260 |
| common_driver | ridge_var_lag4 | 100 | 0.9643 | 0.9835 | 0.040 |
| delayed_effect | mlp_lag12 | 100 | 0.3006 | 0.4043 | 0.090 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6344 | 1.7382 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.2698 | 0.5428 | 0.850 |
| delayed_effect | ridge_var_lag4 | 100 | 0.2758 | 0.3937 | 0.360 |
| proxy_variable | mlp_lag12 | 100 | 1.0919 | 1.1061 | 0.350 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.2296 | 1.2296 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.9519 | 1.0279 | 0.310 |
| proxy_variable | ridge_var_lag4 | 100 | 0.9486 | 0.9667 | 0.060 |
| regime_switch | mlp_lag12 | 100 | 1.0269 | 6.6436 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.2408 | 6.6543 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.9424 | 6.5589 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.9279 | 6.5590 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.1291 | 0.2848 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1569 | 1.1569 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0946 | 0.1202 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.1066 | 0.1588 | 0.000 |
