# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_4090_20260701_seed1_server`
Rows: `1500`
High-F/low-I examples: `156`
High-F/high-effect-error examples: `231`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 300 | 0.5763 | 2.5698 | 2.0410 | 0.743 | 1.9935 |
| pooled_transformer_probe_gated | 300 | 0.5763 | 0.8328 | 0.3431 | 0.000 | 0.2565 |
| pooled_transformer_probe_ridge | 300 | 0.5763 | 1.1637 | 0.7412 | 0.500 | 0.5875 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4114 | 2.0163 | 0.613 | 1.8341 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.7982 | 0.8365 | 0.567 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.7982 | 0.7978 | 0.000 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.7982 | 1.3108 | 0.750 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 0.8448 | 0.467 |
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.1807 | 0.6094 | 0.650 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.1807 | 0.4482 | 0.000 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.1807 | 0.4397 | 0.567 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 0.6857 | 1.000 |
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8368 | 0.8702 | 0.500 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8368 | 0.8362 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8368 | 1.4786 | 0.817 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 1.0222 | 0.600 |
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 0.9539 | 9.4260 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 0.9539 | 1.9699 | 0.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 0.9539 | 2.3098 | 0.017 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 9.3820 | 1.000 |
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 0.1117 | 1.1067 | 1.000 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 0.1117 | 0.1117 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 0.1117 | 0.2798 | 0.350 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.1224 | 0.000 |
