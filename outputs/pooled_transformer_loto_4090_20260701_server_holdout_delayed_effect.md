# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `pooled_transformer_loto_4090_20260701_server_holdout_delayed_effect`
Rows: `300`
High-F/low-I examples: `10`
High-F/high-effect-error examples: `64`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 60 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| pooled_transformer_direct | 60 | 0.9788 | 1.2937 | 0.1742 | 0.250 | 0.3149 |
| pooled_transformer_probe_gated | 60 | 0.9788 | 1.1675 | 0.1440 | 0.000 | 0.1887 |
| pooled_transformer_probe_ridge | 60 | 0.9788 | 1.8321 | 1.3758 | 0.967 | 0.8533 |
| ridge_var_lag12 | 60 | 0.1547 | 0.6857 | 0.4058 | 1.000 | 0.5310 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| delayed_effect | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | pooled_transformer_direct | 60 | 0.9788 | 1.2937 | 0.250 |
| delayed_effect | pooled_transformer_probe_gated | 60 | 0.9788 | 1.1675 | 0.000 |
| delayed_effect | pooled_transformer_probe_ridge | 60 | 0.9788 | 1.8321 | 0.967 |
| delayed_effect | ridge_var_lag12 | 60 | 0.1547 | 0.6857 | 1.000 |
