# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h48_noise0p08`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6343 | 2.5553 | 2.0901 | 0.300 | 3.505 |
| acst_contrast | 20 | 200 | 0.6343 | 1.0467 | 0.5018 | 0.005 | 1.587 |
| acst_contrast | 40 | 200 | 0.6343 | 0.9459 | 0.3730 | 0.000 | 1.474 |
| acst_contrast | 80 | 200 | 0.6343 | 0.9346 | 0.3665 | 0.000 | 1.458 |
| acst_contrast | 160 | 200 | 0.6343 | 0.9380 | 0.3618 | 0.000 | 1.454 |
| acst_diverse | 0 | 200 | 0.6343 | 2.5553 | 2.0901 | 0.300 | 3.505 |
| acst_diverse | 20 | 200 | 0.6343 | 0.9938 | 0.4482 | 0.000 | 1.550 |
| acst_diverse | 40 | 200 | 0.6343 | 0.9516 | 0.3905 | 0.010 | 1.480 |
| acst_diverse | 80 | 200 | 0.6343 | 0.9327 | 0.3575 | 0.000 | 1.447 |
| acst_diverse | 160 | 200 | 0.6343 | 0.9508 | 0.3754 | 0.000 | 1.470 |
| random | 0 | 600 | 0.6343 | 2.5553 | 2.0901 | 0.300 | 3.505 |
| random | 20 | 600 | 0.6343 | 1.3152 | 0.7732 | 0.023 | 1.918 |
| random | 40 | 600 | 0.6343 | 1.0150 | 0.4470 | 0.002 | 1.553 |
| random | 80 | 600 | 0.6343 | 0.9670 | 0.3803 | 0.002 | 1.502 |
| random | 160 | 600 | 0.6343 | 0.9673 | 0.3928 | 0.002 | 1.493 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.650 | 4.3678 | 6.580 |
| acst_contrast | 40 | 40 | 0.625 | 4.6432 | 6.440 |
| acst_contrast | 80 | 80 | 0.613 | 5.2863 | 7.031 |
| acst_contrast | 160 | 160 | 0.525 | 4.5612 | 6.139 |
| acst_diverse | 20 | 20 | 0.900 | 6.3423 | 8.405 |
| acst_diverse | 40 | 40 | 0.825 | 6.9880 | 8.682 |
| acst_diverse | 80 | 80 | 0.787 | 6.8834 | 8.655 |
| acst_diverse | 160 | 160 | 0.581 | 5.0342 | 6.306 |
| random | 20 | 60 | 0.200 | 1.5312 | 2.848 |
| random | 40 | 120 | 0.250 | 2.2743 | 3.617 |
| random | 80 | 240 | 0.242 | 2.0586 | 3.516 |
| random | 160 | 480 | 0.212 | 1.9514 | 3.309 |
