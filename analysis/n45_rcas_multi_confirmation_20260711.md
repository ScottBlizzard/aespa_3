# N45 Radius-Certified Active Search

Decision: **RCAS interacting-policy confirmation fails; stop selector development**

```json
{
  "stage": "multi_policy_confirmation",
  "disposition": "RCAS interacting-policy confirmation fails; stop selector development",
  "confirmation_pass": false,
  "pooled_risk_pass_budgets": {
    "kcenter": [
      15,
      30
    ],
    "policy_kcenter": [
      15,
      30
    ]
  },
  "worst_policy_risk_pass_budgets": {
    "kcenter": [
      15,
      30
    ],
    "policy_kcenter": [
      30
    ]
  },
  "positive_policy_kcenter_discovery_budgets": [
    15,
    30,
    60,
    120
  ],
  "positive_interval_budgets": [
    15,
    30,
    60,
    120
  ],
  "policy_kcenter_rmse_pass_budgets": [],
  "failure_mass_dominance_budgets": [
    120
  ],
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
