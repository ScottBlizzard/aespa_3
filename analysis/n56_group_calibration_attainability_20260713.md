# N56B Target-Unit Group Calibration Attainability

Decision: **PIVOT_REPRESENTATION**

This is a viewed N53 retrospective full-pool oracle diagnosis, not a selectable-label result.

The primary target is fixed before evaluation: add the median pool residual within each declared deployment group to the forecaster's predicted mean effect. Shared-slope and affine rows are sensitivities only.

## RESCOMP

| Source | False risk | Mean worst-group risk | Effect MAE | Trajectory RMSE |
|---|---:|---:|---:|---:|
| direct_reader | 0.809 | 1.000 | 11756.984 | 236035.232 |
| full_pool_group_mean_offset_sensitivity | 0.471 | 0.811 | 16265.494 | 237131.923 |
| full_pool_group_median_offset_oracle | 0.449 | 0.780 | 11747.299 | 236035.924 |
| full_pool_per_group_affine_sensitivity | 0.051 | 0.163 | 1.459 | 205272.065 |
| full_pool_shared_slope_group_intercept_sensitivity | 0.079 | 0.223 | 1.744 | 205272.096 |

```json
{
  "all_finite": true,
  "direct_effect_mae": 11756.984315516087,
  "pass": false,
  "primary_effect_mae": 11747.298514869175,
  "primary_effect_mae_below_direct": true,
  "primary_false_claim_rate": 0.4492857142857143,
  "primary_false_claim_rate_le_0.15": false,
  "primary_mean_worst_group_false_claim_rate": 0.78,
  "primary_mean_worst_group_false_claim_rate_le_0.35": false
}
```

## VAR

| Source | False risk | Mean worst-group risk | Effect MAE | Trajectory RMSE |
|---|---:|---:|---:|---:|
| direct_reader | 0.750 | 1.000 | 64810918.739 | 269617747.729 |
| full_pool_group_mean_offset_sensitivity | 0.508 | 1.000 | 67899225.829 | 275974842.682 |
| full_pool_group_median_offset_oracle | 0.472 | 0.944 | 66830154.999 | 279002148.520 |
| full_pool_per_group_affine_sensitivity | 0.050 | 0.176 | 1.310 | 219973051.713 |
| full_pool_shared_slope_group_intercept_sensitivity | 0.080 | 0.264 | 1.741 | 219973051.722 |

```json
{
  "all_finite": true,
  "direct_effect_mae": 64810918.739046514,
  "pass": false,
  "primary_effect_mae": 66830154.99893387,
  "primary_effect_mae_below_direct": false,
  "primary_false_claim_rate": 0.4720000000000001,
  "primary_false_claim_rate_le_0.15": false,
  "primary_mean_worst_group_false_claim_rate": 0.944,
  "primary_mean_worst_group_false_claim_rate_le_0.35": false
}
```

## Interpretation

Only the preregistered group-median offset controls the decision. A sensitivity cannot rescue a primary failure. An oracle pass establishes target attainability only; it does not authorize a method claim or fresh outcomes.
