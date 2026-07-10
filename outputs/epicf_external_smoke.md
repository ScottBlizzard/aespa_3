# EpiCF External Counterfactual Scenario Report

Run ID: `epicf_external_smoke`
Rows: `72`

Scope: EpiCF provides calibrated ABM factual/counterfactual policy-scenario trajectories. This is an external paired scenario test, not a same-history point-intervention test.

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 12 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 12 | 0.4285 | 0.6627 | 0.3522 | 0.250 | 0.2342 |
| pooled_transformer_direct | 12 | 0.6162 | 1.1247 | 0.9619 | 0.417 | 0.5085 |
| pooled_transformer_probe_gated | 12 | 0.6162 | 0.7527 | 0.5149 | 0.167 | 0.1365 |
| pooled_transformer_probe_ridge | 12 | 0.6162 | 0.6952 | 0.4043 | 0.167 | 0.0790 |
| ridge_var_lag14 | 12 | 1.2408 | 5.0601 | 3.7964 | 0.750 | 3.8193 |

## By Anchor And Model

| Anchor | Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|---:|
| 42 | oracle_scm | 6 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 42 | persistence | 6 | 0.4664 | 0.5849 | 0.2168 | 0.000 |
| 42 | pooled_transformer_direct | 6 | 0.4704 | 1.4416 | 1.0587 | 0.333 |
| 42 | pooled_transformer_probe_gated | 6 | 0.4704 | 0.8214 | 0.5366 | 0.000 |
| 42 | pooled_transformer_probe_ridge | 6 | 0.4704 | 0.6819 | 0.4095 | 0.000 |
| 42 | ridge_var_lag14 | 6 | 0.6200 | 1.9596 | 1.5267 | 0.667 |
| 62 | oracle_scm | 6 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 62 | persistence | 6 | 0.3907 | 0.7406 | 0.4876 | 0.500 |
| 62 | pooled_transformer_direct | 6 | 0.7619 | 0.8077 | 0.8652 | 0.500 |
| 62 | pooled_transformer_probe_gated | 6 | 0.7619 | 0.6839 | 0.4933 | 0.333 |
| 62 | pooled_transformer_probe_ridge | 6 | 0.7619 | 0.7086 | 0.3991 | 0.333 |
| 62 | ridge_var_lag14 | 6 | 1.8617 | 8.1607 | 6.0662 | 0.833 |
