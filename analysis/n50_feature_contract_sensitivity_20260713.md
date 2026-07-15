# N50 Feature-Availability Sensitivity

Overall classification: **partially robust**

N50 is a post-confirmation protocol sensitivity on the locked EpiCF folds, not a new external confirmation. Intervals below are pointwise 95% hierarchical-bootstrap intervals.

| Contract | Mode | B | Discovery contrast [95% CI] | Pooled-risk contrast |
|---|---|---:|---:|---:|
| official_covariates | single | 5 | 0.733 [0.133, 1.333] | -0.0052 |
| official_covariates | single | 10 | 1.200 [0.067, 2.200] | -0.0389 |
| official_covariates | single | 20 | 2.333 [0.933, 3.867] | -0.0559 |
| official_covariates | single | 40 | 2.600 [0.600, 4.333] | 0.0222 |
| official_covariates | multi | 15 | 2.867 [1.667, 4.133] | -0.0170 |
| official_covariates | multi | 30 | 5.333 [3.933, 6.800] | 0.0368 |
| official_covariates | multi | 60 | 10.000 [8.133, 12.067] | 0.0550 |
| official_covariates | multi | 120 | 21.667 [18.133, 25.667] | 0.0356 |
| deployment_factual | single | 5 | 0.200 [-0.467, 0.933] | 0.0386 |
| deployment_factual | single | 10 | 0.867 [-0.067, 1.733] | 0.0765 |
| deployment_factual | single | 20 | 1.200 [-0.133, 2.667] | 0.0627 |
| deployment_factual | single | 40 | 2.133 [0.800, 3.533] | 0.0534 |
| deployment_factual | multi | 15 | 2.667 [1.600, 3.667] | -0.0184 |
| deployment_factual | multi | 30 | 4.267 [2.133, 5.867] | 0.0176 |
| deployment_factual | multi | 60 | 8.933 [7.200, 10.800] | 0.0330 |
| deployment_factual | multi | 120 | 16.800 [14.133, 20.133] | 0.0285 |

## Frozen Decision

```json
{
  "classification": "partially robust",
  "post_confirmation_sensitivity": true,
  "top_level_folds": 5,
  "nested_model_seeds_per_fold": 3,
  "pointwise_primary_intervals": true,
  "contract_pass": {
    "official_covariates": true,
    "deployment_factual": false
  },
  "passed_contracts": [
    "official_covariates"
  ],
  "by_contract": {
    "official_covariates": {
      "single": {
        "mode": "single",
        "discovery_preserved": true,
        "positive_mean_budgets": [
          5,
          10,
          20,
          40
        ],
        "positive_pointwise_interval_budgets": [
          5,
          10,
          20,
          40
        ],
        "support_failure": true,
        "negative_result_pattern_preserved": true,
        "pooled_all_budget_control": false
      },
      "multi": {
        "mode": "multi",
        "discovery_preserved": true,
        "positive_mean_budgets": [
          15,
          30,
          60,
          120
        ],
        "positive_pointwise_interval_budgets": [
          15,
          30,
          60,
          120
        ],
        "support_failure": true,
        "negative_result_pattern_preserved": true,
        "pooled_all_budget_control": false,
        "worst_policy_all_budget_control": false,
        "rmse_all_budget_control": false
      }
    },
    "deployment_factual": {
      "single": {
        "mode": "single",
        "discovery_preserved": false,
        "positive_mean_budgets": [
          5,
          10,
          20,
          40
        ],
        "positive_pointwise_interval_budgets": [
          40
        ],
        "support_failure": true,
        "negative_result_pattern_preserved": false,
        "pooled_all_budget_control": false
      },
      "multi": {
        "mode": "multi",
        "discovery_preserved": true,
        "positive_mean_budgets": [
          15,
          30,
          60,
          120
        ],
        "positive_pointwise_interval_budgets": [
          15,
          30,
          60,
          120
        ],
        "support_failure": true,
        "negative_result_pattern_preserved": true,
        "pooled_all_budget_control": false,
        "worst_policy_all_budget_control": false,
        "rmse_all_budget_control": false
      }
    }
  },
  "bootstrap_draws": 20000
}
```
