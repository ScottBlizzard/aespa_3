# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `representation_probe_smoke_4090_server`
Rows: `40`
High-F/low-I examples: `5`
High-F/high-effect-error examples: `10`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 10 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 10 | 0.7186 | 2.7359 | 2.4629 | 0.700 | 2.0173 |
| tcn_direct | 10 | 1.0372 | 3.2529 | 2.6557 | 0.400 | 2.2157 |
| tcn_probe_ridge | 10 | 1.0372 | 4.0536 | 3.6698 | 0.800 | 3.0165 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 2 | 1.1500 | 1.1097 | 0.500 |
| common_driver | tcn_direct | 2 | 1.4913 | 2.2810 | 0.500 |
| common_driver | tcn_probe_ridge | 2 | 1.4913 | 5.3203 | 1.000 |
| delayed_effect | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 2 | 0.1626 | 0.5745 | 1.000 |
| delayed_effect | tcn_direct | 2 | 0.6354 | 0.6440 | 0.000 |
| delayed_effect | tcn_probe_ridge | 2 | 0.6354 | 0.7489 | 1.000 |
| proxy_variable | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 2 | 1.0298 | 1.0790 | 1.000 |
| proxy_variable | tcn_direct | 2 | 1.6792 | 1.2189 | 0.500 |
| proxy_variable | tcn_probe_ridge | 2 | 1.6792 | 5.0976 | 1.000 |
| regime_switch | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 2 | 1.1843 | 10.8075 | 1.000 |
| regime_switch | tcn_direct | 2 | 0.9325 | 11.7037 | 1.000 |
| regime_switch | tcn_probe_ridge | 2 | 0.9325 | 8.6916 | 0.500 |
| seasonal_confounding | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 2 | 0.0661 | 0.1087 | 0.000 |
| seasonal_confounding | tcn_direct | 2 | 0.4475 | 0.4166 | 0.000 |
| seasonal_confounding | tcn_probe_ridge | 2 | 0.4475 | 0.4099 | 0.500 |
