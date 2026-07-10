# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `representation_probe_local_smoke`
Rows: `20`
High-F/low-I examples: `1`
High-F/high-effect-error examples: `1`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 5 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 5 | 0.6723 | 2.6693 | 2.2382 | 0.400 | 1.9969 |
| tcn_direct | 5 | 1.0364 | 3.0402 | 2.2645 | 0.200 | 2.0038 |
| tcn_probe_ridge | 5 | 1.0364 | 4.4335 | 3.8261 | 0.800 | 3.3971 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 1 | 0.8956 | 0.8548 | 0.000 |
| common_driver | tcn_direct | 1 | 0.8214 | 0.8216 | 0.000 |
| common_driver | tcn_probe_ridge | 1 | 0.8214 | 2.1200 | 1.000 |
| delayed_effect | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 1 | 0.1610 | 0.6510 | 1.000 |
| delayed_effect | tcn_direct | 1 | 0.9411 | 1.0829 | 0.000 |
| delayed_effect | tcn_probe_ridge | 1 | 0.9411 | 1.3157 | 1.000 |
| proxy_variable | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 1 | 1.3887 | 1.3020 | 0.000 |
| proxy_variable | tcn_direct | 1 | 1.4498 | 1.4607 | 0.000 |
| proxy_variable | tcn_probe_ridge | 1 | 1.4498 | 15.4087 | 1.000 |
| regime_switch | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 1 | 0.8414 | 10.4381 | 1.000 |
| regime_switch | tcn_direct | 1 | 0.9175 | 10.7855 | 1.000 |
| regime_switch | tcn_probe_ridge | 1 | 0.9175 | 2.1739 | 0.000 |
| seasonal_confounding | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 1 | 0.0749 | 0.1005 | 0.000 |
| seasonal_confounding | tcn_direct | 1 | 1.0521 | 1.0505 | 0.000 |
| seasonal_confounding | tcn_probe_ridge | 1 | 1.0521 | 1.1491 | 1.000 |
