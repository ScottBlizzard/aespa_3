# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_smoke_local`
Rows: `50`
High-F/low-I examples: `3`
High-F/high-effect-error examples: `10`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 10 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 10 | 1.2739 | 2.7412 | 2.3667 | 0.900 | 1.4673 |
| pooled_transformer_probe_gated | 10 | 1.2739 | 3.0667 | 1.9773 | 0.400 | 1.7928 |
| pooled_transformer_probe_ridge | 10 | 1.2739 | 3.1058 | 2.6027 | 0.800 | 1.8319 |
| ridge_var_lag12 | 10 | 0.6271 | 2.4827 | 2.0475 | 0.600 | 1.8556 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 2 | 0.8991 | 1.0223 | 1.000 |
| common_driver | pooled_transformer_probe_gated | 2 | 0.8991 | 0.9061 | 0.000 |
| common_driver | pooled_transformer_probe_ridge | 2 | 0.8991 | 0.8096 | 1.000 |
| common_driver | ridge_var_lag12 | 2 | 1.1755 | 1.1114 | 0.000 |
| delayed_effect | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 2 | 1.4065 | 1.3914 | 0.500 |
| delayed_effect | pooled_transformer_probe_gated | 2 | 1.4065 | 1.4726 | 0.500 |
| delayed_effect | pooled_transformer_probe_ridge | 2 | 1.4065 | 1.7793 | 0.500 |
| delayed_effect | ridge_var_lag12 | 2 | 0.2161 | 0.6054 | 1.000 |
| proxy_variable | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | pooled_transformer_direct | 2 | 1.4453 | 1.2386 | 1.000 |
| proxy_variable | pooled_transformer_probe_gated | 2 | 1.4453 | 1.2475 | 0.500 |
| proxy_variable | pooled_transformer_probe_ridge | 2 | 1.4453 | 1.6574 | 1.000 |
| proxy_variable | ridge_var_lag12 | 2 | 0.8618 | 0.8680 | 1.000 |
| regime_switch | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | pooled_transformer_direct | 2 | 1.1010 | 9.5895 | 1.000 |
| regime_switch | pooled_transformer_probe_gated | 2 | 1.1010 | 10.1804 | 1.000 |
| regime_switch | pooled_transformer_probe_ridge | 2 | 1.1010 | 8.3621 | 0.500 |
| regime_switch | ridge_var_lag12 | 2 | 0.8136 | 9.7035 | 1.000 |
| seasonal_confounding | oracle_scm | 2 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | pooled_transformer_direct | 2 | 1.5174 | 0.4641 | 1.000 |
| seasonal_confounding | pooled_transformer_probe_gated | 2 | 1.5174 | 1.5267 | 0.000 |
| seasonal_confounding | pooled_transformer_probe_ridge | 2 | 1.5174 | 2.9206 | 1.000 |
| seasonal_confounding | ridge_var_lag12 | 2 | 0.0685 | 0.1253 | 0.000 |
