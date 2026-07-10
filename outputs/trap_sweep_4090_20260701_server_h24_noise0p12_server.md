# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h24_noise0p12`
Rows: `2500`
High-F/low-I examples: `151`
High-F/high-effect-error examples: `458`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.6687 | 1.7811 | 1.3216 | 0.512 | 1.1124 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.2106 | 2.2789 | 1.2607 | 0.200 | 1.0683 |
| ridge_var_lag12 | 500 | 0.6018 | 1.7557 | 1.3056 | 0.630 | 1.1539 |
| ridge_var_lag4 | 500 | 0.5959 | 1.6720 | 1.2196 | 0.508 | 1.0760 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 1.0183 | 1.1211 | 0.680 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 1.0665 | 1.0665 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.9158 | 1.0181 | 0.460 |
| common_driver | ridge_var_lag4 | 100 | 0.8985 | 0.9248 | 0.240 |
| delayed_effect | mlp_lag12 | 100 | 0.2750 | 0.4325 | 0.350 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.6167 | 1.8196 | 0.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.2401 | 0.6953 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.2529 | 0.4675 | 0.960 |
| proxy_variable | mlp_lag12 | 100 | 0.9607 | 0.9821 | 0.560 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 1.0599 | 1.0599 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.8609 | 1.0057 | 0.690 |
| proxy_variable | ridge_var_lag4 | 100 | 0.8491 | 0.8943 | 0.340 |
| regime_switch | mlp_lag12 | 100 | 0.9600 | 6.0804 | 0.970 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 1.1367 | 6.2752 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8977 | 5.9187 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.8770 | 5.9182 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.1298 | 0.2894 | 0.000 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.1733 | 1.1733 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0944 | 0.1405 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.1022 | 0.1550 | 0.000 |
