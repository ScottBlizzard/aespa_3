# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h12_noise0p12`
Rows: `2500`
High-F/low-I examples: `190`
High-F/high-effect-error examples: `447`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.6039 | 1.4972 | 1.0561 | 0.464 | 0.8933 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.1502 | 2.1003 | 1.0779 | 0.400 | 0.9501 |
| ridge_var_lag12 | 500 | 0.5372 | 1.4640 | 1.0588 | 0.590 | 0.9268 |
| ridge_var_lag4 | 500 | 0.5242 | 1.3591 | 0.9710 | 0.452 | 0.8349 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 0.8791 | 0.9819 | 0.510 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 0.8871 | 0.8871 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.8171 | 0.8821 | 0.550 |
| common_driver | ridge_var_lag4 | 100 | 0.7563 | 0.7566 | 0.410 |
| delayed_effect | mlp_lag12 | 100 | 0.2307 | 0.4650 | 0.280 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.7004 | 2.0599 | 1.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.1922 | 0.8408 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.2266 | 0.5473 | 0.610 |
| proxy_variable | mlp_lag12 | 100 | 0.8764 | 0.8934 | 0.570 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 0.8191 | 0.8191 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.7482 | 0.9391 | 0.730 |
| proxy_variable | ridge_var_lag4 | 100 | 0.7396 | 0.8099 | 0.530 |
| regime_switch | mlp_lag12 | 100 | 0.9066 | 4.8402 | 0.870 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 0.9506 | 5.3416 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8358 | 4.4902 | 0.670 |
| regime_switch | ridge_var_lag4 | 100 | 0.7988 | 4.5206 | 0.700 |
| seasonal_confounding | mlp_lag12 | 100 | 0.1266 | 0.3056 | 0.090 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.3938 | 1.3938 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0928 | 0.1679 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0997 | 0.1611 | 0.010 |
