# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h12_noise0p12`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.5359 | 1.4652 | 1.0871 | 0.410 | 2.984 |
| acst_contrast | 20 | 200 | 0.5359 | 0.9864 | 0.5416 | 0.300 | 3.898 |
| acst_contrast | 40 | 200 | 0.5359 | 0.7281 | 0.3141 | 0.080 | 1.454 |
| acst_contrast | 80 | 200 | 0.5359 | 0.7097 | 0.2753 | 0.070 | 1.355 |
| acst_contrast | 160 | 200 | 0.5359 | 0.7389 | 0.3184 | 0.070 | 1.385 |
| acst_diverse | 0 | 200 | 0.5359 | 1.4652 | 1.0871 | 0.410 | 2.984 |
| acst_diverse | 20 | 200 | 0.5359 | 0.7395 | 0.3615 | 0.220 | 1.538 |
| acst_diverse | 40 | 200 | 0.5359 | 0.7772 | 0.3782 | 0.105 | 1.562 |
| acst_diverse | 80 | 200 | 0.5359 | 0.7606 | 0.3334 | 0.085 | 1.488 |
| acst_diverse | 160 | 200 | 0.5359 | 0.7516 | 0.3176 | 0.115 | 1.493 |
| random | 0 | 600 | 0.5359 | 1.4652 | 1.0871 | 0.410 | 2.984 |
| random | 20 | 600 | 0.5359 | 0.8957 | 0.4598 | 0.077 | 1.664 |
| random | 40 | 600 | 0.5359 | 0.7557 | 0.3169 | 0.093 | 1.464 |
| random | 80 | 600 | 0.5359 | 0.7532 | 0.3051 | 0.093 | 1.453 |
| random | 160 | 600 | 0.5359 | 0.7635 | 0.3276 | 0.090 | 1.467 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.500 | 1.9184 | 5.297 |
| acst_contrast | 40 | 40 | 0.400 | 1.6676 | 4.717 |
| acst_contrast | 80 | 80 | 0.388 | 1.5039 | 4.172 |
| acst_contrast | 160 | 160 | 0.369 | 1.3759 | 3.552 |
| acst_diverse | 20 | 20 | 0.700 | 2.7487 | 6.872 |
| acst_diverse | 40 | 40 | 0.675 | 2.6235 | 6.198 |
| acst_diverse | 80 | 80 | 0.675 | 2.0914 | 5.002 |
| acst_diverse | 160 | 160 | 0.662 | 2.0500 | 4.179 |
| random | 20 | 60 | 0.383 | 0.7502 | 2.369 |
| random | 40 | 120 | 0.442 | 1.1290 | 3.189 |
| random | 80 | 240 | 0.392 | 0.9908 | 2.793 |
| random | 160 | 480 | 0.352 | 0.9700 | 2.812 |
