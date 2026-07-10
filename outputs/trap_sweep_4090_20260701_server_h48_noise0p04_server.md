# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h48_noise0p04`
Rows: `2500`
High-F/low-I examples: `185`
High-F/high-effect-error examples: `470`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.7004 | 4.6931 | 4.2234 | 0.372 | 3.9927 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2985 | 5.1942 | 4.1531 | 0.200 | 3.8956 |
| ridge_var_lag12 | 500 | 0.6002 | 4.6199 | 4.1823 | 0.484 | 4.0197 |
| ridge_var_lag4 | 500 | 0.5991 | 4.6618 | 4.1729 | 0.422 | 4.0627 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.2011 | 1.1804 | 0.510 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.1935 | 1.1935 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9821 | 1.0491 | 0.260 |
| common_driver | ridge_var_lag4 | 100 | 0.9643 | 0.9835 | 0.040 |
| delayed_effect | mlp_lag12 | 100 | 0.1124 | 0.3388 | 0.000 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6719 | 1.7786 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.0930 | 0.4807 | 0.850 |
| delayed_effect | ridge_var_lag4 | 100 | 0.0950 | 0.4146 | 0.960 |
| proxy_variable | mlp_lag12 | 100 | 1.0919 | 1.1061 | 0.350 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.2296 | 1.2296 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.9519 | 1.0279 | 0.310 |
| proxy_variable | ridge_var_lag4 | 100 | 0.9486 | 0.9667 | 0.060 |
| regime_switch | mlp_lag12 | 100 | 1.0272 | 20.5678 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.2408 | 20.6123 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.9424 | 20.4613 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.9279 | 20.4628 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0693 | 0.2724 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1567 | 1.1567 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0316 | 0.0805 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0596 | 0.4812 | 0.050 |
