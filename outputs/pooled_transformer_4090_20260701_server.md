# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_4090_20260701_server`
Rows: `1500`
High-F/low-I examples: `171`
High-F/high-effect-error examples: `252`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 300 | 0.5816 | 2.7542 | 2.0290 | 0.497 | 2.1727 |
| pooled_transformer_probe_gated | 300 | 0.5816 | 0.7736 | 0.3052 | 0.000 | 0.1920 |
| pooled_transformer_probe_ridge | 300 | 0.5816 | 1.0662 | 0.6775 | 0.527 | 0.4846 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4114 | 2.0163 | 0.613 | 1.8341 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.7939 | 0.7928 | 0.167 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.7939 | 0.7956 | 0.000 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.7939 | 1.2514 | 0.767 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 0.8448 | 0.467 |
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.2309 | 1.4177 | 0.750 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.2309 | 0.4210 | 0.000 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.2309 | 0.4219 | 0.683 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 0.6857 | 1.000 |
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8635 | 0.8256 | 0.567 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8635 | 0.8637 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8635 | 1.4683 | 0.833 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 1.0222 | 0.600 |
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 0.9530 | 9.4966 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 0.9530 | 1.7212 | 0.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 0.9530 | 1.9374 | 0.000 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 9.3820 | 1.000 |
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 0.0666 | 1.2385 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 0.0666 | 0.0666 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 0.0666 | 0.2520 | 0.350 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.1224 | 0.000 |
