# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h48_noise0p04`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6242 | 4.6859 | 4.2080 | 0.330 | 6.786 |
| acst_contrast | 20 | 200 | 0.6242 | 1.4129 | 0.9162 | 0.065 | 2.084 |
| acst_contrast | 40 | 200 | 0.6242 | 1.1602 | 0.6368 | 0.010 | 1.779 |
| acst_contrast | 80 | 200 | 0.6242 | 1.2246 | 0.7036 | 0.000 | 1.830 |
| acst_contrast | 160 | 200 | 0.6242 | 1.1852 | 0.6447 | 0.010 | 1.771 |
| acst_diverse | 0 | 200 | 0.6242 | 4.6859 | 4.2080 | 0.330 | 6.786 |
| acst_diverse | 20 | 200 | 0.6242 | 1.4354 | 1.0222 | 0.230 | 2.166 |
| acst_diverse | 40 | 200 | 0.6242 | 1.1648 | 0.6493 | 0.060 | 1.801 |
| acst_diverse | 80 | 200 | 0.6242 | 1.1635 | 0.6418 | 0.000 | 1.748 |
| acst_diverse | 160 | 200 | 0.6242 | 1.1618 | 0.6225 | 0.000 | 1.731 |
| random | 0 | 600 | 0.6242 | 4.6859 | 4.2080 | 0.330 | 6.786 |
| random | 20 | 600 | 0.6242 | 1.7982 | 1.2901 | 0.030 | 2.541 |
| random | 40 | 600 | 0.6242 | 1.3204 | 0.8090 | 0.003 | 1.985 |
| random | 80 | 600 | 0.6242 | 1.2947 | 0.7921 | 0.005 | 1.925 |
| random | 160 | 600 | 0.6242 | 1.2492 | 0.7269 | 0.000 | 1.862 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.450 | 8.9407 | 12.409 |
| acst_contrast | 40 | 40 | 0.500 | 9.1257 | 12.025 |
| acst_contrast | 80 | 80 | 0.537 | 9.0832 | 11.954 |
| acst_contrast | 160 | 160 | 0.425 | 7.2540 | 10.331 |
| acst_diverse | 20 | 20 | 0.850 | 12.9788 | 15.857 |
| acst_diverse | 40 | 40 | 0.900 | 14.1617 | 17.043 |
| acst_diverse | 80 | 80 | 0.787 | 12.7784 | 15.676 |
| acst_diverse | 160 | 160 | 0.662 | 10.1250 | 12.130 |
| random | 20 | 60 | 0.233 | 3.1235 | 5.112 |
| random | 40 | 120 | 0.292 | 4.5861 | 6.921 |
| random | 80 | 240 | 0.321 | 4.1857 | 6.640 |
| random | 160 | 480 | 0.271 | 3.9325 | 6.382 |
