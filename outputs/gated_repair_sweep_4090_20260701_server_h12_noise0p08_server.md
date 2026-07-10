# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h12_noise0p08`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.5211 | 2.1432 | 1.7616 | 0.445 | 4.428 |
| acst_contrast | 20 | 200 | 0.5211 | 1.2196 | 0.8605 | 0.305 | 5.332 |
| acst_contrast | 40 | 200 | 0.5211 | 0.8469 | 0.4485 | 0.095 | 1.652 |
| acst_contrast | 80 | 200 | 0.5211 | 0.7760 | 0.3755 | 0.055 | 1.483 |
| acst_contrast | 160 | 200 | 0.5211 | 0.8126 | 0.3967 | 0.050 | 1.596 |
| acst_diverse | 0 | 200 | 0.5211 | 2.1432 | 1.7616 | 0.445 | 4.428 |
| acst_diverse | 20 | 200 | 0.5211 | 0.8353 | 0.4895 | 0.265 | 1.887 |
| acst_diverse | 40 | 200 | 0.5211 | 0.8345 | 0.4215 | 0.140 | 1.817 |
| acst_diverse | 80 | 200 | 0.5211 | 0.8111 | 0.3976 | 0.125 | 1.778 |
| acst_diverse | 160 | 200 | 0.5211 | 0.8449 | 0.4224 | 0.130 | 1.949 |
| random | 0 | 600 | 0.5211 | 2.1432 | 1.7616 | 0.445 | 4.428 |
| random | 20 | 600 | 0.5211 | 0.9822 | 0.5760 | 0.092 | 1.869 |
| random | 40 | 600 | 0.5211 | 0.7960 | 0.3886 | 0.092 | 1.610 |
| random | 80 | 600 | 0.5211 | 0.8164 | 0.3980 | 0.100 | 1.644 |
| random | 160 | 600 | 0.5211 | 0.8255 | 0.4141 | 0.095 | 1.658 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.300 | 1.6203 | 5.439 |
| acst_contrast | 40 | 40 | 0.350 | 2.3737 | 6.295 |
| acst_contrast | 80 | 80 | 0.325 | 2.0479 | 5.655 |
| acst_contrast | 160 | 160 | 0.356 | 2.0596 | 5.393 |
| acst_diverse | 20 | 20 | 0.750 | 4.7163 | 11.087 |
| acst_diverse | 40 | 40 | 0.800 | 4.7321 | 10.223 |
| acst_diverse | 80 | 80 | 0.812 | 4.2290 | 8.414 |
| acst_diverse | 160 | 160 | 0.744 | 3.7287 | 6.487 |
| random | 20 | 60 | 0.350 | 1.2558 | 3.443 |
| random | 40 | 120 | 0.442 | 1.8556 | 4.699 |
| random | 80 | 240 | 0.417 | 1.6662 | 4.189 |
| random | 160 | 480 | 0.360 | 1.5832 | 4.145 |
