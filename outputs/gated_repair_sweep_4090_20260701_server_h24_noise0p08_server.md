# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h24_noise0p08`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6407 | 2.3987 | 1.9791 | 0.435 | 3.514 |
| acst_contrast | 20 | 200 | 0.6407 | 0.9736 | 0.4270 | 0.065 | 1.654 |
| acst_contrast | 40 | 200 | 0.6407 | 0.9425 | 0.4289 | 0.000 | 1.601 |
| acst_contrast | 80 | 200 | 0.6407 | 0.9282 | 0.3910 | 0.000 | 1.581 |
| acst_contrast | 160 | 200 | 0.6407 | 0.9483 | 0.4248 | 0.000 | 1.577 |
| acst_diverse | 0 | 200 | 0.6407 | 2.3987 | 1.9791 | 0.435 | 3.514 |
| acst_diverse | 20 | 200 | 0.6407 | 0.9703 | 0.4221 | 0.015 | 1.625 |
| acst_diverse | 40 | 200 | 0.6407 | 0.9361 | 0.4192 | 0.005 | 1.584 |
| acst_diverse | 80 | 200 | 0.6407 | 0.9270 | 0.3857 | 0.005 | 1.548 |
| acst_diverse | 160 | 200 | 0.6407 | 0.9195 | 0.3815 | 0.000 | 1.542 |
| random | 0 | 600 | 0.6407 | 2.3987 | 1.9791 | 0.435 | 3.514 |
| random | 20 | 600 | 0.6407 | 1.1533 | 0.6221 | 0.005 | 1.854 |
| random | 40 | 600 | 0.6407 | 0.9519 | 0.4096 | 0.005 | 1.591 |
| random | 80 | 600 | 0.6407 | 0.9268 | 0.3839 | 0.000 | 1.560 |
| random | 160 | 600 | 0.6407 | 0.9694 | 0.4191 | 0.000 | 1.601 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.700 | 3.8614 | 7.011 |
| acst_contrast | 40 | 40 | 0.625 | 4.2008 | 7.235 |
| acst_contrast | 80 | 80 | 0.600 | 4.1976 | 6.628 |
| acst_contrast | 160 | 160 | 0.562 | 3.5740 | 5.633 |
| acst_diverse | 20 | 20 | 0.900 | 4.5034 | 8.195 |
| acst_diverse | 40 | 40 | 0.925 | 5.6707 | 8.685 |
| acst_diverse | 80 | 80 | 0.925 | 5.6303 | 8.014 |
| acst_diverse | 160 | 160 | 0.838 | 4.5621 | 5.960 |
| random | 20 | 60 | 0.367 | 1.4311 | 2.700 |
| random | 40 | 120 | 0.375 | 2.1491 | 4.116 |
| random | 80 | 240 | 0.438 | 1.8989 | 3.634 |
| random | 160 | 480 | 0.354 | 1.8533 | 3.500 |
