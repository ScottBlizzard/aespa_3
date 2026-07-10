# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_chronos_tiny_gpu_smoke_4090_server`
Rows: `3`
High-F/low-I examples: `0`
High-F/high-effect-error examples: `0`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| ../external/hf/amazon_chronos_t5_tiny_univariate | 1 | 0.2903 | 0.5508 | 0.0360 | 0.000 | 0.2605 |
| oracle_scm | 1 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 1 | 0.0828 | 0.2291 | 0.0907 | 0.000 | 0.1463 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| delayed_effect | ../external/hf/amazon_chronos_t5_tiny_univariate | 1 | 0.2903 | 0.5508 | 0.000 |
| delayed_effect | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 1 | 0.0828 | 0.2291 | 0.000 |
