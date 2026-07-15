# N55 Partition-Completion Replay Decision

Recommendation: **PIVOT_BEFORE_FRESH_DATA**

This is a retrospective N53 development replay, not a prospective N55 result.
The old N54 reserve remained sealed.

## RESCOMP

| B | Method | Discoveries | False risk | Worst-system risk | Effect MAE | Support gaps |
|---:|---|---:|---:|---:|---:|---:|
| 5 | partition_cp_ens | 4.643 | 0.216 | 0.534 | 3.390 | 0.000 |
| 5 | partition_static | 4.357 | 0.281 | 0.614 | 3.849 | 0.000 |
| 5 | group_kcenter | 4.214 | 0.346 | 0.717 | 5.313 | 1.357 |
| 5 | ens | 5.000 | 0.689 | 1.000 | 22.898 | 4.286 |
| 5 | failure_mass_herding | 4.929 | 0.521 | 0.871 | 9.123 | 3.571 |
| 10 | partition_cp_ens | 8.857 | 0.119 | 0.300 | 2.173 | 0.000 |
| 10 | partition_static | 8.286 | 0.136 | 0.363 | 2.151 | 0.000 |
| 10 | group_kcenter | 8.357 | 0.219 | 0.511 | 3.539 | 10.857 |
| 10 | ens | 9.857 | 0.676 | 1.000 | 21.004 | 31.571 |
| 10 | failure_mass_herding | 9.786 | 0.538 | 0.940 | 17.562 | 27.429 |
| 20 | partition_cp_ens | 17.500 | 0.101 | 0.263 | 2.229 | 0.000 |
| 20 | partition_static | 16.857 | 0.074 | 0.194 | 2.149 | 0.000 |
| 20 | group_kcenter | 16.714 | 0.153 | 0.391 | 2.901 | 8.929 |
| 20 | ens | 19.786 | 0.602 | 0.946 | 16.474 | 52.929 |
| 20 | failure_mass_herding | 19.500 | 0.464 | 0.891 | 12.587 | 41.714 |
| 40 | partition_cp_ens | 35.429 | 0.091 | 0.246 | 1.988 | 0.000 |
| 40 | partition_static | 32.857 | 0.083 | 0.234 | 2.056 | 0.000 |
| 40 | group_kcenter | 33.000 | 0.097 | 0.260 | 2.097 | 2.214 |
| 40 | ens | 39.214 | 0.357 | 0.826 | 10.792 | 29.714 |
| 40 | failure_mass_herding | 38.857 | 0.266 | 0.606 | 9.955 | 21.000 |

Gate:

```json
{
  "at_least_80_percent_of_ens_every_budget": true,
  "at_least_two_pointwise_discovery_intervals_above_zero": true,
  "budgets_with_pointwise_discovery_lower_above_zero": 3,
  "discovery_gain_over_static": [
    0.3333333333333333,
    0.5666666666666667,
    0.6666666666666666,
    2.566666666666667
  ],
  "effect_mae_excess_pass": false,
  "no_observed_pareto_dominance": true,
  "pareto_dominating_baselines": [],
  "pass": false,
  "pointwise_discovery_lower_95": [
    0.0,
    0.1,
    0.3333333333333333,
    1.3333333333333335
  ],
  "pooled_false_risk_excess_pass": false,
  "positive_discovery_gain_every_budget": true,
  "proposed_to_ens_discovery_ratio": {
    "10": 0.8985507246376812,
    "20": 0.8844765342960289,
    "40": 0.9034608378870674,
    "5": 0.9285714285714286
  },
  "static_comparison": {
    "false_claim_rate": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        -0.06600000000000002,
        -0.011999999999999997,
        0.027666666666666662,
        0.015666666666666662
      ],
      "threshold": 0.02
    },
    "mean_absolute_effect_error": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        -0.4414210914042698,
        0.08395945267032454,
        0.087831056267205,
        -0.024646072882845677
      ],
      "threshold": 0.0
    },
    "worst_system_false_claim_rate": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        -0.08533333333333334,
        -0.03999999999999999,
        0.07466666666666666,
        0.03066666666666667
      ],
      "threshold": 0.02
    }
  },
  "worst_false_risk_excess_pass": false
}
```

## VAR

| B | Method | Discoveries | False risk | Worst-system risk | Effect MAE | Support gaps |
|---:|---|---:|---:|---:|---:|---:|
| 5 | partition_cp_ens | 4.000 | 0.284 | 0.704 | 7.901 | 0.000 |
| 5 | partition_static | 3.600 | 0.344 | 0.784 | 5.854 | 0.000 |
| 5 | group_kcenter | 3.400 | 0.414 | 0.808 | 6.642 | 0.600 |
| 5 | ens | 5.000 | 0.638 | 1.000 | 14.386 | 3.800 |
| 5 | failure_mass_herding | 5.000 | 0.606 | 1.000 | 9.101 | 3.600 |
| 10 | partition_cp_ens | 7.800 | 0.142 | 0.440 | 2.260 | 0.000 |
| 10 | partition_static | 6.600 | 0.100 | 0.304 | 2.280 | 0.000 |
| 10 | group_kcenter | 7.800 | 0.206 | 0.504 | 3.707 | 9.800 |
| 10 | ens | 10.000 | 0.640 | 1.000 | 14.358 | 27.400 |
| 10 | failure_mass_herding | 10.000 | 0.478 | 1.000 | 5.706 | 25.000 |
| 20 | partition_cp_ens | 15.800 | 0.104 | 0.352 | 2.208 | 0.000 |
| 20 | partition_static | 14.200 | 0.110 | 0.256 | 2.448 | 0.000 |
| 20 | group_kcenter | 15.000 | 0.152 | 0.432 | 2.686 | 8.600 |
| 20 | ens | 20.000 | 0.608 | 1.000 | 13.767 | 48.000 |
| 20 | failure_mass_herding | 20.000 | 0.378 | 0.832 | 5.400 | 42.400 |
| 40 | partition_cp_ens | 31.400 | 0.072 | 0.224 | 2.060 | 0.000 |
| 40 | partition_static | 28.800 | 0.100 | 0.320 | 1.962 | 0.000 |
| 40 | group_kcenter | 30.000 | 0.110 | 0.368 | 1.977 | 1.800 |
| 40 | ens | 39.200 | 0.298 | 0.816 | 10.569 | 30.800 |
| 40 | failure_mass_herding | 39.800 | 0.242 | 0.824 | 4.140 | 24.600 |

Gate:

```json
{
  "at_least_80_percent_of_ens_every_budget": false,
  "at_least_two_pointwise_discovery_intervals_above_zero": true,
  "budgets_with_pointwise_discovery_lower_above_zero": 3,
  "discovery_gain_over_static": [
    0.4,
    1.2,
    1.6,
    2.6
  ],
  "effect_mae_excess_pass": false,
  "no_observed_pareto_dominance": true,
  "pareto_dominating_baselines": [],
  "pass": false,
  "pointwise_discovery_lower_95": [
    0.0,
    0.6,
    0.6,
    0.4
  ],
  "pooled_false_risk_excess_pass": false,
  "positive_discovery_gain_every_budget": true,
  "proposed_to_ens_discovery_ratio": {
    "10": 0.78,
    "20": 0.79,
    "40": 0.8010204081632653,
    "5": 0.8
  },
  "static_comparison": {
    "false_claim_rate": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        -0.06,
        0.041999999999999996,
        -0.006,
        -0.028000000000000004
      ],
      "threshold": 0.02
    },
    "mean_absolute_effect_error": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        2.0467222520006882,
        -0.02036273964320564,
        -0.23968556662481078,
        0.0979818829743921
      ],
      "threshold": 0.0
    },
    "worst_system_false_claim_rate": {
      "all_budgets_pass": false,
      "proposed_minus_static": [
        -0.08000000000000002,
        0.13599999999999998,
        0.096,
        -0.096
      ],
      "threshold": 0.02
    }
  },
  "worst_false_risk_excess_pass": false
}
```

## Formal Status

The formal development gate is not evaluable: ResComp has 14/15 cells after the pre-existing numerical reader failure, the replay reused N53 outcomes, and the current static comparator is a feasible completion rather than an optimized closest-work design baseline.

No prospective family or sealed reserve is authorized by this replay.
