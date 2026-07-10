# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h24_noise0p12`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6604 | 1.7300 | 1.3203 | 0.495 | 2.613 |
| acst_contrast | 20 | 200 | 0.6604 | 0.8788 | 0.3567 | 0.005 | 1.459 |
| acst_contrast | 40 | 200 | 0.6604 | 0.8750 | 0.3120 | 0.005 | 1.405 |
| acst_contrast | 80 | 200 | 0.6604 | 0.9053 | 0.3424 | 0.005 | 1.464 |
| acst_contrast | 160 | 200 | 0.6604 | 0.8651 | 0.2994 | 0.005 | 1.396 |
| acst_diverse | 0 | 200 | 0.6604 | 1.7300 | 1.3203 | 0.495 | 2.613 |
| acst_diverse | 20 | 200 | 0.6604 | 0.8765 | 0.3186 | 0.050 | 1.458 |
| acst_diverse | 40 | 200 | 0.6604 | 0.8621 | 0.2727 | 0.015 | 1.390 |
| acst_diverse | 80 | 200 | 0.6604 | 0.8884 | 0.3164 | 0.005 | 1.431 |
| acst_diverse | 160 | 200 | 0.6604 | 0.8910 | 0.3224 | 0.005 | 1.412 |
| random | 0 | 600 | 0.6604 | 1.7300 | 1.3203 | 0.495 | 2.613 |
| random | 20 | 600 | 0.6604 | 1.0136 | 0.4346 | 0.010 | 1.590 |
| random | 40 | 600 | 0.6604 | 0.8708 | 0.3017 | 0.007 | 1.402 |
| random | 80 | 600 | 0.6604 | 0.8868 | 0.3059 | 0.005 | 1.412 |
| random | 160 | 600 | 0.6604 | 0.8889 | 0.3100 | 0.005 | 1.420 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.700 | 2.4671 | 4.600 |
| acst_contrast | 40 | 40 | 0.650 | 2.3582 | 4.138 |
| acst_contrast | 80 | 80 | 0.637 | 2.4818 | 4.016 |
| acst_contrast | 160 | 160 | 0.550 | 2.1645 | 3.687 |
| acst_diverse | 20 | 20 | 1.000 | 3.6327 | 5.584 |
| acst_diverse | 40 | 40 | 0.925 | 3.4554 | 5.199 |
| acst_diverse | 80 | 80 | 0.925 | 3.4394 | 5.048 |
| acst_diverse | 160 | 160 | 0.825 | 2.7384 | 3.894 |
| random | 20 | 60 | 0.350 | 0.9616 | 2.061 |
| random | 40 | 120 | 0.442 | 1.4223 | 2.961 |
| random | 80 | 240 | 0.450 | 1.2439 | 2.599 |
| random | 160 | 480 | 0.400 | 1.2344 | 2.530 |
