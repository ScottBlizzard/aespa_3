# N43 Zero-Retuning EpiCF Transfer

Decision: **scope ICAS to FI-Bench; external transfer gate failed**

## Paired ICAS Minus K-Center

| Learner | B | Discovery [95% CI] | False claim [95% CI] | Scenario RMSE [95% CI] |
|---|---:|---:|---:|---:|
| gated_ridge | 5 | 1.667 [1.067, 2.200] | 0.1213 [0.0296, 0.2194] | 0.2174 [0.0907, 0.3562] |
| gated_ridge | 10 | 2.933 [1.867, 3.800] | 0.0938 [-0.0219, 0.2210] | 0.1535 [-0.0086, 0.2907] |
| gated_ridge | 20 | 5.000 [3.733, 6.200] | -0.0164 [-0.0602, 0.0358] | -0.0161 [-0.1247, 0.0973] |
| gated_ridge | 40 | 8.400 [5.800, 11.000] | 0.0565 [0.0201, 0.1046] | 0.0381 [-0.0283, 0.1329] |
| ridge | 5 | 1.667 [1.000, 2.200] | 0.1071 [0.0185, 0.2015] | 0.2289 [0.1006, 0.3707] |
| ridge | 10 | 2.933 [1.867, 3.800] | 0.0793 [0.0077, 0.1756] | 0.1831 [0.0705, 0.3051] |
| ridge | 20 | 5.000 [3.733, 6.200] | -0.0015 [-0.0327, 0.0321] | 0.0350 [-0.0512, 0.1175] |
| ridge | 40 | 8.400 [5.800, 10.933] | 0.0173 [-0.0127, 0.0444] | 0.0024 [-0.0351, 0.0384] |

## Locked Gate Readout

```json
{
  "primary_transfer_pass": false,
  "broad_transfer_pass": false,
  "risk_pass_budgets": [
    20
  ],
  "positive_discovery_budgets": [
    5,
    10,
    20,
    40
  ],
  "discovery_interval_budgets": [
    5,
    10,
    20,
    40
  ],
  "continuous_risk_pass_budgets": [
    20
  ],
  "ridge_risk_pass_budgets": [
    20,
    40
  ],
  "disposition": "scope ICAS to FI-Bench; external transfer gate failed",
  "split_seeds": [
    0,
    1,
    2,
    3,
    4
  ],
  "model_seeds": [
    0,
    1,
    2
  ],
  "split_model_units": 15,
  "bootstrap_draws": 20000
}
```
