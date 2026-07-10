# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h48_noise0p08`
Rows: `2500`
High-F/low-I examples: `157`
High-F/high-effect-error examples: `462`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.7249 | 2.5981 | 2.1135 | 0.382 | 1.8732 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2954 | 3.0915 | 2.0471 | 0.200 | 1.7961 |
| ridge_var_lag12 | 500 | 0.6247 | 2.5350 | 2.0756 | 0.484 | 1.9104 |
| ridge_var_lag4 | 500 | 0.6220 | 2.5039 | 2.0395 | 0.332 | 1.8819 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.2016 | 1.1812 | 0.520 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.1935 | 1.1935 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9821 | 1.0491 | 0.260 |
| common_driver | ridge_var_lag4 | 100 | 0.9643 | 0.9835 | 0.040 |
| delayed_effect | mlp_lag12 | 100 | 0.2059 | 0.3375 | 0.040 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6565 | 1.7621 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.1837 | 0.5077 | 0.850 |
| delayed_effect | ridge_var_lag4 | 100 | 0.1879 | 0.3618 | 0.560 |
| proxy_variable | mlp_lag12 | 100 | 1.0919 | 1.1061 | 0.350 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.2296 | 1.2296 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.9519 | 1.0279 | 0.310 |
| proxy_variable | ridge_var_lag4 | 100 | 0.9486 | 0.9667 | 0.060 |
| regime_switch | mlp_lag12 | 100 | 1.0269 | 10.0868 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.2408 | 10.1157 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.9424 | 9.9930 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.9279 | 9.9938 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0983 | 0.2788 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1568 | 1.1568 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0632 | 0.0976 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0814 | 0.2139 | 0.000 |
