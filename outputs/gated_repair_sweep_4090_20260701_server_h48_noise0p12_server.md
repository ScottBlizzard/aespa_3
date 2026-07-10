# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h48_noise0p12`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.6771 | 1.8851 | 1.3922 | 0.295 | 2.554 |
| acst_contrast | 20 | 200 | 0.6771 | 0.9973 | 0.4248 | 0.030 | 1.454 |
| acst_contrast | 40 | 200 | 0.6771 | 0.9002 | 0.3100 | 0.050 | 1.334 |
| acst_contrast | 80 | 200 | 0.6771 | 0.8823 | 0.2791 | 0.010 | 1.304 |
| acst_contrast | 160 | 200 | 0.6771 | 0.9195 | 0.2836 | 0.005 | 1.342 |
| acst_diverse | 0 | 200 | 0.6771 | 1.8851 | 1.3922 | 0.295 | 2.554 |
| acst_diverse | 20 | 200 | 0.6771 | 0.9849 | 0.4579 | 0.125 | 1.474 |
| acst_diverse | 40 | 200 | 0.6771 | 0.8792 | 0.2667 | 0.010 | 1.297 |
| acst_diverse | 80 | 200 | 0.6771 | 0.8860 | 0.2463 | 0.005 | 1.300 |
| acst_diverse | 160 | 200 | 0.6771 | 0.8842 | 0.2517 | 0.005 | 1.301 |
| random | 0 | 600 | 0.6771 | 1.8851 | 1.3922 | 0.295 | 2.554 |
| random | 20 | 600 | 0.6771 | 1.0875 | 0.4835 | 0.020 | 1.542 |
| random | 40 | 600 | 0.6771 | 0.9041 | 0.2710 | 0.007 | 1.333 |
| random | 80 | 600 | 0.6771 | 0.9143 | 0.2885 | 0.005 | 1.343 |
| random | 160 | 600 | 0.6771 | 0.9060 | 0.2774 | 0.005 | 1.331 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.600 | 2.8970 | 4.270 |
| acst_contrast | 40 | 40 | 0.600 | 3.0291 | 4.514 |
| acst_contrast | 80 | 80 | 0.512 | 2.8266 | 4.269 |
| acst_contrast | 160 | 160 | 0.469 | 2.5247 | 3.835 |
| acst_diverse | 20 | 20 | 0.850 | 3.6681 | 5.174 |
| acst_diverse | 40 | 40 | 0.775 | 4.1468 | 5.504 |
| acst_diverse | 80 | 80 | 0.762 | 4.1817 | 5.342 |
| acst_diverse | 160 | 160 | 0.631 | 3.2310 | 4.276 |
| random | 20 | 60 | 0.233 | 1.0187 | 2.198 |
| random | 40 | 120 | 0.300 | 1.5136 | 2.653 |
| random | 80 | 240 | 0.283 | 1.3632 | 2.570 |
| random | 160 | 480 | 0.250 | 1.3104 | 2.487 |
