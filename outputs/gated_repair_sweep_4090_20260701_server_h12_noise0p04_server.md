# ACST Budget Curve Report

Run ID: `gated_repair_sweep_4090_20260701_server_h12_noise0p04`
Rows: `5000`
Pool examples: `400`
Test examples: `200`

## Curve

| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |
|---|---:|---:|---:|---:|---:|---:|---:|
| acst_contrast | 0 | 200 | 0.5056 | 4.1789 | 3.7910 | 0.430 | 8.227 |
| acst_contrast | 20 | 200 | 0.5056 | 2.3670 | 2.0524 | 0.335 | 18.127 |
| acst_contrast | 40 | 200 | 0.5056 | 1.6776 | 1.3065 | 0.270 | 13.287 |
| acst_contrast | 80 | 200 | 0.5056 | 1.5040 | 1.1173 | 0.240 | 11.529 |
| acst_contrast | 160 | 200 | 0.5056 | 1.0015 | 0.6122 | 0.060 | 1.966 |
| acst_diverse | 0 | 200 | 0.5056 | 4.1789 | 3.7910 | 0.430 | 8.227 |
| acst_diverse | 20 | 200 | 0.5056 | 1.2478 | 0.9391 | 0.330 | 2.952 |
| acst_diverse | 40 | 200 | 0.5056 | 1.0131 | 0.6501 | 0.130 | 2.134 |
| acst_diverse | 80 | 200 | 0.5056 | 1.1249 | 0.7585 | 0.105 | 2.344 |
| acst_diverse | 160 | 200 | 0.5056 | 1.0552 | 0.6685 | 0.145 | 2.490 |
| random | 0 | 600 | 0.5056 | 4.1789 | 3.7910 | 0.430 | 8.227 |
| random | 20 | 600 | 0.5056 | 1.3754 | 1.0117 | 0.108 | 2.626 |
| random | 40 | 600 | 0.5056 | 0.9957 | 0.6224 | 0.103 | 2.095 |
| random | 80 | 600 | 0.5056 | 1.0770 | 0.6963 | 0.110 | 2.248 |
| random | 160 | 600 | 0.5056 | 1.0675 | 0.6849 | 0.067 | 2.103 |

## Exposure Curve

| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |
|---|---:|---:|---:|---:|---:|
| acst_contrast | 20 | 20 | 0.250 | 3.7171 | 11.716 |
| acst_contrast | 40 | 40 | 0.250 | 3.7361 | 11.005 |
| acst_contrast | 80 | 80 | 0.312 | 4.0350 | 10.584 |
| acst_contrast | 160 | 160 | 0.344 | 4.7575 | 10.283 |
| acst_diverse | 20 | 20 | 0.750 | 10.1383 | 21.797 |
| acst_diverse | 40 | 40 | 0.700 | 8.7037 | 19.490 |
| acst_diverse | 80 | 80 | 0.762 | 9.0333 | 18.045 |
| acst_diverse | 160 | 160 | 0.781 | 8.1255 | 13.873 |
| random | 20 | 60 | 0.400 | 2.7758 | 5.625 |
| random | 40 | 120 | 0.475 | 4.1046 | 9.237 |
| random | 80 | 240 | 0.442 | 3.7096 | 7.853 |
| random | 160 | 480 | 0.388 | 3.5061 | 7.887 |
