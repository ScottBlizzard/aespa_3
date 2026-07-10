# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_amp_smoke_local`
Rows: `25`
High-F/low-I examples: `4`
High-F/high-effect-error examples: `10`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 5 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 5 | 1.0321 | 2.7420 | 2.4017 | 0.800 | 1.7098 |
| pooled_transformer_probe_gated | 5 | 1.0321 | 3.8006 | 2.8185 | 0.400 | 2.7684 |
| pooled_transformer_probe_ridge | 5 | 1.0321 | 4.7687 | 4.5492 | 1.000 | 3.7365 |
| ridge_var_lag12 | 5 | 0.6723 | 2.6281 | 2.1654 | 0.600 | 1.9558 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 1 | 0.9404 | 0.7985 | 1.000 |
| common_driver | pooled_transformer_probe_gated | 1 | 0.9404 | 0.9389 | 0.000 |
| common_driver | pooled_transformer_probe_ridge | 1 | 0.9404 | 1.2592 | 1.000 |
| common_driver | ridge_var_lag12 | 1 | 0.8956 | 0.8774 | 1.000 |
| delayed_effect | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 1 | 1.2646 | 1.6562 | 1.000 |
| delayed_effect | pooled_transformer_probe_gated | 1 | 1.2646 | 1.5963 | 0.000 |
| delayed_effect | pooled_transformer_probe_ridge | 1 | 1.2646 | 1.2012 | 1.000 |
| delayed_effect | ridge_var_lag12 | 1 | 0.1610 | 0.9233 | 1.000 |
| proxy_variable | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 1 | 0.4379 | 0.6384 | 0.000 |
| proxy_variable | pooled_transformer_probe_gated | 1 | 0.4379 | 5.2044 | 1.000 |
| proxy_variable | pooled_transformer_probe_ridge | 1 | 0.4379 | 10.2834 | 1.000 |
| proxy_variable | ridge_var_lag12 | 1 | 1.3887 | 1.2799 | 0.000 |
| regime_switch | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 1 | 0.9314 | 9.3505 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 1 | 0.9314 | 9.7456 | 1.000 |
| regime_switch | pooled_transformer_probe_ridge | 1 | 0.9314 | 8.8696 | 1.000 |
| regime_switch | ridge_var_lag12 | 1 | 0.8414 | 9.9379 | 1.000 |
| seasonal_confounding | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 1 | 1.5863 | 1.2663 | 1.000 |
| seasonal_confounding | pooled_transformer_probe_gated | 1 | 1.5863 | 1.5177 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 1 | 1.5863 | 2.2298 | 1.000 |
| seasonal_confounding | ridge_var_lag12 | 1 | 0.0749 | 0.1218 | 0.000 |
