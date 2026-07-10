# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `trap_sweep_4090_20260701_server_h12_noise0p04`
Rows: `2500`
High-F/low-I examples: `195`
High-F/high-effect-error examples: `465`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 500 | 0.5659 | 4.1966 | 3.7691 | 0.506 | 3.6307 |
| oracle_scm | 500 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 500 | 1.1616 | 4.8109 | 3.7873 | 0.400 | 3.6492 |
| ridge_var_lag12 | 500 | 0.4996 | 4.1361 | 3.7681 | 0.656 | 3.6365 |
| ridge_var_lag4 | 500 | 0.4860 | 4.1356 | 3.7915 | 0.742 | 3.6496 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 100 | 0.8791 | 0.9819 | 0.510 |
| common_driver | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 100 | 0.8871 | 0.8871 | 0.000 |
| common_driver | ridge_var_lag12 | 100 | 0.8171 | 0.8821 | 0.550 |
| common_driver | ridge_var_lag4 | 100 | 0.7563 | 0.7566 | 0.410 |
| delayed_effect | mlp_lag12 | 100 | 0.1037 | 0.5345 | 0.350 |
| delayed_effect | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 100 | 1.7561 | 2.1234 | 1.000 |
| delayed_effect | ridge_var_lag12 | 100 | 0.0662 | 0.8365 | 1.000 |
| delayed_effect | ridge_var_lag4 | 100 | 0.0764 | 0.7267 | 1.000 |
| proxy_variable | mlp_lag12 | 100 | 0.8764 | 0.8934 | 0.570 |
| proxy_variable | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 100 | 0.8191 | 0.8191 | 0.000 |
| proxy_variable | ridge_var_lag12 | 100 | 0.7482 | 0.9391 | 0.730 |
| proxy_variable | ridge_var_lag4 | 100 | 0.7396 | 0.8099 | 0.530 |
| regime_switch | mlp_lag12 | 100 | 0.9066 | 18.2672 | 1.000 |
| regime_switch | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 100 | 0.9506 | 18.8295 | 1.000 |
| regime_switch | ridge_var_lag12 | 100 | 0.8358 | 17.8788 | 1.000 |
| regime_switch | ridge_var_lag4 | 100 | 0.7988 | 17.9093 | 1.000 |
| seasonal_confounding | mlp_lag12 | 100 | 0.0637 | 0.3059 | 0.100 |
| seasonal_confounding | oracle_scm | 100 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 100 | 1.3952 | 1.3952 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 100 | 0.0310 | 0.1441 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 100 | 0.0588 | 0.4754 | 0.770 |
