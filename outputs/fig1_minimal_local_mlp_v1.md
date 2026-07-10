# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_minimal_local_mlp_v1`
Rows: `125`
High-F/low-I examples: `8`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 25 | 0.6773 | 2.4616 | 2.0043 | 0.520 | 1.7843 |
| oracle_scm | 25 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 25 | 1.2222 | 3.0353 | 1.9314 | 0.200 | 1.8131 |
| ridge_var_lag12 | 25 | 0.6335 | 2.3938 | 1.9559 | 0.560 | 1.7603 |
| ridge_var_lag4 | 25 | 0.6081 | 2.3527 | 1.9008 | 0.520 | 1.7446 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 5 | 1.1534 | 1.1794 | 0.800 |
| common_driver | oracle_scm | 5 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 5 | 1.3725 | 1.3725 | 0.000 |
| common_driver | ridge_var_lag12 | 5 | 1.0895 | 0.9828 | 0.200 |
| common_driver | ridge_var_lag4 | 5 | 0.9930 | 1.0033 | 0.200 |
| delayed_effect | mlp_lag12 | 5 | 0.2065 | 0.4157 | 0.200 |
| delayed_effect | oracle_scm | 5 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 5 | 1.6098 | 1.8168 | 0.000 |
| delayed_effect | ridge_var_lag12 | 5 | 0.1686 | 0.6194 | 1.000 |
| delayed_effect | ridge_var_lag4 | 5 | 0.1680 | 0.4656 | 1.000 |
| proxy_variable | mlp_lag12 | 5 | 0.9582 | 0.8348 | 0.600 |
| proxy_variable | oracle_scm | 5 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 5 | 0.9791 | 0.9791 | 0.000 |
| proxy_variable | ridge_var_lag12 | 5 | 0.9566 | 1.1253 | 0.600 |
| proxy_variable | ridge_var_lag4 | 5 | 0.9341 | 0.9564 | 0.400 |
| regime_switch | mlp_lag12 | 5 | 0.9726 | 9.6024 | 1.000 |
| regime_switch | oracle_scm | 5 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 5 | 0.9862 | 9.8448 | 1.000 |
| regime_switch | ridge_var_lag12 | 5 | 0.8885 | 9.1266 | 1.000 |
| regime_switch | ridge_var_lag4 | 5 | 0.8644 | 9.1183 | 1.000 |
| seasonal_confounding | mlp_lag12 | 5 | 0.0959 | 0.2760 | 0.000 |
| seasonal_confounding | oracle_scm | 5 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 5 | 1.1633 | 1.1633 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 5 | 0.0642 | 0.1148 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 5 | 0.0810 | 0.2197 | 0.000 |
