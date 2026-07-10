# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `representation_probe_trapfeat_ridge10_4090_20260701_server`
Rows: `800`
High-F/low-I examples: `69`
High-F/high-effect-error examples: `121`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 200 | 0.5864 | 2.4550 | 2.0365 | 0.645 | 1.8685 |
| tcn_direct | 200 | 0.6407 | 2.3987 | 1.9791 | 0.435 | 1.7581 |
| tcn_probe_ridge | 200 | 0.6407 | 0.9885 | 0.5769 | 0.405 | 0.3478 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 40 | 0.9635 | 1.0639 | 0.550 |
| common_driver | tcn_direct | 40 | 0.9862 | 1.0172 | 0.425 |
| common_driver | tcn_probe_ridge | 40 | 0.9862 | 1.2172 | 0.725 |
| delayed_effect | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 40 | 0.1689 | 0.7024 | 1.000 |
| delayed_effect | tcn_direct | 40 | 0.1940 | 0.3526 | 0.000 |
| delayed_effect | tcn_probe_ridge | 40 | 0.1940 | 0.3166 | 0.300 |
| proxy_variable | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 40 | 0.8321 | 0.9966 | 0.675 |
| proxy_variable | tcn_direct | 40 | 0.9543 | 0.9880 | 0.750 |
| proxy_variable | tcn_probe_ridge | 40 | 0.9543 | 1.2883 | 0.825 |
| regime_switch | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 40 | 0.9061 | 9.3900 | 1.000 |
| regime_switch | tcn_direct | 40 | 0.9821 | 9.4226 | 1.000 |
| regime_switch | tcn_probe_ridge | 40 | 0.9821 | 1.9324 | 0.000 |
| seasonal_confounding | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 40 | 0.0616 | 0.1219 | 0.000 |
| seasonal_confounding | tcn_direct | 40 | 0.0869 | 0.2133 | 0.000 |
| seasonal_confounding | tcn_probe_ridge | 40 | 0.0869 | 0.1877 | 0.175 |
