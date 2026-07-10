# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h24_noise0p04`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6270 | 4.4382 | 4.0611 | 0.415 | 6.251 |
| acst_contrast | 20 | 200 | 0.6270 | 1.2500 | 0.8503 | 0.255 | 2.064 |
| acst_contrast | 40 | 200 | 0.6270 | 1.1594 | 0.6577 | 0.020 | 1.958 |
| acst_contrast | 80 | 200 | 0.6270 | 1.1623 | 0.6352 | 0.005 | 1.947 |
| acst_contrast | 160 | 200 | 0.6270 | 1.1566 | 0.6341 | 0.005 | 1.907 |
| acst_diverse | 0 | 200 | 0.6270 | 4.4382 | 4.0611 | 0.415 | 6.251 |
| acst_diverse | 20 | 200 | 0.6270 | 1.3657 | 0.8840 | 0.075 | 2.421 |
| acst_diverse | 40 | 200 | 0.6270 | 1.2036 | 0.7064 | 0.025 | 2.263 |
| acst_diverse | 80 | 200 | 0.6270 | 1.1292 | 0.6198 | 0.000 | 1.897 |
| acst_diverse | 160 | 200 | 0.6270 | 1.1434 | 0.6045 | 0.005 | 1.901 |
| random | 0 | 600 | 0.6270 | 4.4382 | 4.0611 | 0.415 | 6.251 |
| random | 20 | 600 | 0.6270 | 1.6836 | 1.1899 | 0.013 | 2.607 |
| random | 40 | 600 | 0.6270 | 1.2555 | 0.7469 | 0.002 | 2.045 |
| random | 80 | 600 | 0.6270 | 1.2156 | 0.6993 | 0.002 | 1.998 |
| random | 160 | 600 | 0.6270 | 1.2153 | 0.6920 | 0.002 | 1.978 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.750 | 10.4075 | 15.379 |
| acst_contrast | 40 | 40 | 0.700 | 8.9235 | 13.130 |
| acst_contrast | 80 | 80 | 0.700 | 9.7411 | 13.246 |
| acst_contrast | 160 | 160 | 0.625 | 7.9121 | 10.491 |
| acst_diverse | 20 | 20 | 0.950 | 11.2776 | 16.972 |
| acst_diverse | 40 | 40 | 0.950 | 12.5293 | 17.531 |
| acst_diverse | 80 | 80 | 0.912 | 11.2614 | 14.823 |
| acst_diverse | 160 | 160 | 0.812 | 9.5276 | 11.794 |
| random | 20 | 60 | 0.333 | 2.9810 | 4.207 |
| random | 40 | 120 | 0.350 | 4.4526 | 7.072 |
| random | 80 | 240 | 0.375 | 3.9847 | 6.454 |
| random | 160 | 480 | 0.338 | 3.8188 | 5.864 |
