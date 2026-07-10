# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_amp_1p5_4090_20260701_server`
Rows: `1500`
High-F/low-I examples: `191`
High-F/high-effect-error examples: `245`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 300 | 0.5816 | 2.6676 | 1.9782 | 0.627 | 2.0860 |
| pooled_transformer_probe_gated | 300 | 0.5816 | 0.8320 | 0.3312 | 0.207 | 0.2505 |
| pooled_transformer_probe_ridge | 300 | 0.5816 | 1.9078 | 1.3343 | 0.757 | 1.3262 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4331 | 1.9780 | 0.667 | 1.8559 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.7939 | 0.8469 | 0.433 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.7939 | 0.7976 | 0.033 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.7939 | 1.7979 | 0.883 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 0.9372 | 0.633 |
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.2309 | 1.3413 | 0.950 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.2309 | 0.5891 | 1.000 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.2309 | 1.6323 | 1.000 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 1.0177 | 0.967 |
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8635 | 0.8546 | 0.650 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8635 | 0.8637 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8635 | 2.1215 | 0.900 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 1.1640 | 0.733 |
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 0.9530 | 9.1090 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 0.9530 | 1.8433 | 0.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 0.9530 | 2.2566 | 0.000 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 8.8769 | 1.000 |
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 0.0666 | 1.1862 | 0.100 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 0.0666 | 0.0666 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 0.0666 | 1.7304 | 1.000 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.1699 | 0.000 |
