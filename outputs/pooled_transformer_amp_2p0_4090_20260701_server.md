# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_amp_2p0_4090_20260701_server`
Rows: `1500`
High-F/low-I examples: `214`
High-F/high-effect-error examples: `248`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 300 | 0.5816 | 2.6542 | 1.9458 | 0.747 | 2.0726 |
| pooled_transformer_probe_gated | 300 | 0.5816 | 0.9071 | 0.3442 | 0.210 | 0.3255 |
| pooled_transformer_probe_ridge | 300 | 0.5816 | 3.0433 | 2.0150 | 0.797 | 2.4617 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4816 | 1.9398 | 0.703 | 1.9043 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.7939 | 0.8942 | 0.533 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.7939 | 0.8098 | 0.050 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.7939 | 2.8569 | 0.983 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 1.0551 | 0.750 |
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.2309 | 1.4610 | 1.000 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.2309 | 0.7675 | 1.000 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.2309 | 2.9142 | 1.000 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 1.3522 | 0.983 |
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8635 | 0.8853 | 0.683 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8635 | 0.8648 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8635 | 3.2299 | 1.000 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 1.3322 | 0.800 |
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 0.9530 | 8.8365 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 0.9530 | 2.0268 | 0.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 0.9530 | 3.2457 | 0.000 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 8.4487 | 0.983 |
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 0.0666 | 1.1938 | 0.517 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 0.0666 | 0.0666 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 0.0666 | 2.9697 | 1.000 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.2199 | 0.000 |
