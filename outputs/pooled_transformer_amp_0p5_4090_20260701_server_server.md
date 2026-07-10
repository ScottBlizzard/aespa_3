# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_amp_0p5_4090_20260701_server`
Rows: `1500`
High-F/low-I examples: `178`
High-F/high-effect-error examples: `243`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 300 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 300 | 0.5816 | 2.6003 | 2.1179 | 0.580 | 2.0187 |
| pooled_transformer_probe_gated | 300 | 0.5816 | 0.8402 | 0.3425 | 0.047 | 0.2586 |
| pooled_transformer_probe_ridge | 300 | 0.5816 | 2.9336 | 1.9455 | 0.757 | 2.3520 |
| ridge_var_lag12 | 300 | 0.5773 | 2.4224 | 2.0546 | 0.460 | 1.8451 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.7939 | 0.7830 | 0.100 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.7939 | 0.7941 | 0.000 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.7939 | 3.0270 | 1.000 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 0.7943 | 0.150 |
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.2309 | 0.4049 | 0.467 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.2309 | 0.3506 | 0.233 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.2309 | 4.0604 | 1.000 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 0.3639 | 0.867 |
| proxy_variable | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 60 | 0.8635 | 0.8671 | 0.383 |
| proxy_variable | pooled_transformer_probe_gated | 60 | 0.8635 | 0.8666 | 0.000 |
| proxy_variable | pooled_transformer_probe_ridge | 60 | 0.8635 | 2.8884 | 0.983 |
| proxy_variable | ridge_var_lag12 | 60 | 0.8775 | 0.9201 | 0.283 |
| regime_switch | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 60 | 0.9530 | 10.0547 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 60 | 0.9530 | 2.1232 | 0.000 |
| regime_switch | pooled_transformer_probe_ridge | 60 | 0.9530 | 2.6750 | 0.000 |
| regime_switch | ridge_var_lag12 | 60 | 0.9979 | 9.9521 | 1.000 |
| seasonal_confounding | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 60 | 0.0666 | 0.8918 | 0.950 |
| seasonal_confounding | pooled_transformer_probe_gated | 60 | 0.0666 | 0.0666 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 60 | 0.0666 | 2.0172 | 0.800 |
| seasonal_confounding | ridge_var_lag12 | 60 | 0.0630 | 0.0817 | 0.000 |
