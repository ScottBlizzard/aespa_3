# N48 Correction-Readout Robustness

Decision: **cross-readout discovery--correction conflict**

## RCAS Minus Policy-Stratified K-Center

| Readout | B | Discovery | False claim | Worst false | RMSE | Worst RMSE |
|---|---:|---:|---:|---:|---:|---:|
| extra_trees | 15 | +1.53 | +0.045 | +0.059 | +0.089 | +0.116 |
| extra_trees | 30 | +5.00 | +0.056 | +0.091 | +0.072 | +0.098 |
| extra_trees | 60 | +13.80 | +0.014 | +0.032 | +0.042 | +0.061 |
| extra_trees | 120 | +28.53 | +0.011 | +0.020 | +0.045 | +0.069 |
| gated_extra_trees | 15 | +1.53 | +0.041 | +0.077 | +0.068 | +0.118 |
| gated_extra_trees | 30 | +5.00 | +0.055 | +0.084 | +0.057 | +0.081 |
| gated_extra_trees | 60 | +13.80 | +0.029 | +0.039 | +0.047 | +0.072 |
| gated_extra_trees | 120 | +28.53 | +0.015 | +0.023 | +0.063 | +0.106 |
| gated_ridge | 15 | +1.53 | +0.014 | +0.064 | +0.010 | +0.051 |
| gated_ridge | 30 | +5.00 | +0.011 | +0.015 | +0.003 | +0.019 |
| gated_ridge | 60 | +13.80 | +0.032 | +0.039 | +0.005 | +0.019 |
| gated_ridge | 120 | +28.53 | +0.034 | +0.051 | +0.014 | +0.037 |
| radius_1nn | 15 | +1.53 | -0.047 | -0.038 | -0.058 | -0.100 |
| radius_1nn | 30 | +5.00 | -0.009 | -0.009 | -0.045 | -0.086 |
| radius_1nn | 60 | +13.80 | +0.008 | -0.003 | -0.003 | -0.010 |
| radius_1nn | 120 | +28.53 | +0.027 | +0.060 | +0.061 | +0.103 |
| ridge | 15 | +1.53 | -0.001 | -0.011 | +0.008 | +0.039 |
| ridge | 30 | +5.00 | +0.003 | -0.028 | +0.013 | +0.022 |
| ridge | 60 | +13.80 | -0.015 | -0.056 | -0.013 | -0.004 |
| ridge | 120 | +28.53 | +0.008 | -0.003 | +0.010 | +0.011 |
| standardized_5nn | 15 | +1.53 | -0.059 | -0.073 | +0.034 | +0.072 |
| standardized_5nn | 30 | +5.00 | -0.017 | -0.040 | +0.038 | +0.069 |
| standardized_5nn | 60 | +13.80 | +0.017 | +0.056 | +0.049 | +0.080 |
| standardized_5nn | 120 | +28.53 | +0.035 | +0.088 | +0.088 | +0.175 |

## Locked Decision

```json
{
  "disposition": "cross-readout discovery--correction conflict",
  "cross_readout_conflict": true,
  "gate_specific_conflict": false,
  "theorem_aligned_success": false,
  "supporting_readouts": [
    "extra_trees",
    "gated_extra_trees",
    "gated_ridge",
    "ridge",
    "standardized_5nn"
  ],
  "readouts": {
    "extra_trees": {
      "adverse_budgets": [
        15,
        30,
        60,
        120
      ],
      "joint_improvement_budgets": [],
      "pooled_binary_pass_budgets": [
        60,
        120
      ],
      "worst_binary_pass_budgets": [],
      "rmse_pass_budgets": [],
      "supports_conflict": true
    },
    "gated_extra_trees": {
      "adverse_budgets": [
        15,
        30,
        60,
        120
      ],
      "joint_improvement_budgets": [],
      "pooled_binary_pass_budgets": [
        120
      ],
      "worst_binary_pass_budgets": [],
      "rmse_pass_budgets": [],
      "supports_conflict": true
    },
    "gated_ridge": {
      "adverse_budgets": [
        15,
        30,
        60,
        120
      ],
      "joint_improvement_budgets": [],
      "pooled_binary_pass_budgets": [
        15,
        30
      ],
      "worst_binary_pass_budgets": [
        30
      ],
      "rmse_pass_budgets": [],
      "supports_conflict": true
    },
    "radius_1nn": {
      "adverse_budgets": [
        120
      ],
      "joint_improvement_budgets": [
        15,
        30
      ],
      "pooled_binary_pass_budgets": [
        15,
        30,
        60
      ],
      "worst_binary_pass_budgets": [
        15,
        30,
        60
      ],
      "rmse_pass_budgets": [
        15,
        30,
        60
      ],
      "supports_conflict": false
    },
    "ridge": {
      "adverse_budgets": [
        15,
        30,
        120
      ],
      "joint_improvement_budgets": [
        60
      ],
      "pooled_binary_pass_budgets": [
        15,
        30,
        60,
        120
      ],
      "worst_binary_pass_budgets": [
        15,
        30,
        60,
        120
      ],
      "rmse_pass_budgets": [
        60
      ],
      "supports_conflict": true
    },
    "standardized_5nn": {
      "adverse_budgets": [
        15,
        30,
        60,
        120
      ],
      "joint_improvement_budgets": [],
      "pooled_binary_pass_budgets": [
        15,
        30,
        60
      ],
      "worst_binary_pass_budgets": [
        15,
        30
      ],
      "rmse_pass_budgets": [],
      "supports_conflict": true
    }
  },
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
