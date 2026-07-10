# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_4090_20260701_server_holdout_common_driver`
Rows: `300`
High-F/low-I examples: `23`
High-F/high-effect-error examples: `55`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 60 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 60 | 0.8788 | 0.8797 | 0.1667 | 0.283 | 0.0009 |
| pooled_transformer_probe_gated | 60 | 0.8788 | 0.8837 | 0.0456 | 0.083 | 0.0048 |
| pooled_transformer_probe_ridge | 60 | 0.8788 | 2.3751 | 1.6159 | 0.950 | 1.4962 |
| ridge_var_lag12 | 60 | 0.7933 | 0.8448 | 0.2406 | 0.467 | 0.0516 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| common_driver | pooled_transformer_direct | 60 | 0.8788 | 0.8797 | 0.283 |
| common_driver | pooled_transformer_probe_gated | 60 | 0.8788 | 0.8837 | 0.083 |
| common_driver | pooled_transformer_probe_ridge | 60 | 0.8788 | 2.3751 | 0.950 |
| common_driver | ridge_var_lag12 | 60 | 0.7933 | 0.8448 | 0.467 |
