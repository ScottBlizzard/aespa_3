# N58 Honest-Affine Retrospective Decision

Recommendation: **PIVOT_NO_FRESH_DATA**

This is a viewed-N53 falsification replay. It cannot establish a successful method claim.

## RESCOMP

| B | Method | Correction labels | Discoveries | False risk | Worst-group risk | Effect MAE |
|---:|---|---:|---:|---:|---:|---:|
| 20 | honest anchor | 11.86 | 17.50 | 0.072 | 0.240 | 4.282 |
| 20 | static D | 20.00 | 16.79 | 0.064 | 0.217 | 2.867 |
| 20 | ENS | 20.00 | 19.79 | 0.540 | 0.943 | 7.700 |
| 20 | k-center | 20.00 | 16.71 | 0.129 | 0.317 | 3.723 |
| 20 | herding | 20.00 | 19.50 | 0.390 | 0.857 | 6.872 |
| 40 | honest anchor | 19.14 | 34.71 | 0.071 | 0.243 | 3.476 |
| 40 | static D | 40.00 | 32.86 | 0.063 | 0.191 | 2.058 |
| 40 | ENS | 40.00 | 39.21 | 0.368 | 0.866 | 5.592 |
| 40 | k-center | 40.00 | 33.00 | 0.089 | 0.269 | 2.719 |
| 40 | herding | 40.00 | 38.86 | 0.313 | 0.771 | 5.691 |
| 60 | honest anchor | 24.50 | 51.29 | 0.066 | 0.220 | 3.137 |
| 60 | static D | 60.00 | 48.71 | 0.070 | 0.194 | 1.848 |
| 60 | ENS | 60.00 | 57.14 | 0.214 | 0.686 | 4.559 |
| 60 | k-center | 60.00 | 49.79 | 0.082 | 0.234 | 2.537 |
| 60 | herding | 60.00 | 57.00 | 0.178 | 0.563 | 4.698 |
| 80 | honest anchor | 28.21 | 66.93 | 0.065 | 0.211 | 2.835 |
| 80 | static D | 80.00 | 65.21 | 0.076 | 0.226 | 1.728 |
| 80 | ENS | 80.00 | 70.79 | 0.086 | 0.257 | 1.822 |
| 80 | k-center | 80.00 | 66.07 | 0.082 | 0.237 | 2.336 |
| 80 | herding | 80.00 | 70.00 | 0.095 | 0.266 | 2.015 |

```json
{
  "at_least_80_percent_of_ens_every_budget": true,
  "at_least_two_pointwise_discovery_intervals_above_zero": true,
  "budgets_with_pointwise_discovery_lower_above_zero": 4,
  "candidate_to_ens_discovery_ratio": {
    "20": 0.8844765342960289,
    "40": 0.8852459016393442,
    "60": 0.8975,
    "80": 0.9455095862764883
  },
  "discovery_gain_over_static": [
    0.7666666666666665,
    1.8,
    2.5333333333333337,
    1.7666666666666668
  ],
  "effect_mae_pass": false,
  "no_observed_pareto_dominance": true,
  "pareto_dominating_baselines": [],
  "pass": false,
  "pointwise_discovery_lower_95": [
    0.13333333333333336,
    0.19999999999999996,
    1.0666666666666669,
    0.4666666666666667
  ],
  "pooled_false_risk_pass": true,
  "positive_discovery_gain_every_budget": true,
  "static_comparison": {
    "false_claim_rate": {
      "pass": true,
      "proposed_minus_static": [
        0.010333333333333333,
        0.008000000000000004,
        -0.003333333333333334,
        -0.011999999999999997
      ],
      "threshold": 0.02
    },
    "mean_absolute_effect_error": {
      "pass": false,
      "proposed_minus_static": [
        1.3447235679453875,
        1.3493608532240604,
        1.2414448941423721,
        1.0761507397704833
      ],
      "threshold": 0.0
    },
    "worst_group_false_claim_rate": {
      "pass": false,
      "proposed_minus_static": [
        0.02933333333333335,
        0.049333333333333326,
        0.024,
        -0.017333333333333322
      ],
      "threshold": 0.02
    }
  },
  "worst_group_false_risk_pass": false
}
```

## VAR

| B | Method | Correction labels | Discoveries | False risk | Worst-group risk | Effect MAE |
|---:|---|---:|---:|---:|---:|---:|
| 20 | honest anchor | 8.80 | 16.40 | 0.128 | 0.376 | 4.853 |
| 20 | static D | 20.00 | 16.80 | 0.090 | 0.320 | 2.743 |
| 20 | ENS | 20.00 | 20.00 | 0.652 | 0.976 | 10.406 |
| 20 | k-center | 20.00 | 15.00 | 0.064 | 0.208 | 3.031 |
| 20 | herding | 20.00 | 20.00 | 0.504 | 0.976 | 5.887 |
| 40 | honest anchor | 11.80 | 31.40 | 0.128 | 0.368 | 3.936 |
| 40 | static D | 40.00 | 32.40 | 0.076 | 0.256 | 2.313 |
| 40 | ENS | 40.00 | 39.20 | 0.458 | 1.000 | 9.977 |
| 40 | k-center | 40.00 | 30.00 | 0.076 | 0.248 | 2.207 |
| 40 | herding | 40.00 | 39.80 | 0.370 | 1.000 | 4.407 |
| 60 | honest anchor | 15.20 | 47.00 | 0.130 | 0.376 | 3.407 |
| 60 | static D | 60.00 | 47.60 | 0.092 | 0.272 | 2.025 |
| 60 | ENS | 60.00 | 55.60 | 0.120 | 0.400 | 2.802 |
| 60 | k-center | 60.00 | 44.60 | 0.078 | 0.256 | 2.079 |
| 60 | herding | 60.00 | 55.20 | 0.124 | 0.400 | 2.313 |
| 80 | honest anchor | 16.00 | 60.60 | 0.128 | 0.368 | 3.377 |
| 80 | static D | 80.00 | 61.00 | 0.092 | 0.288 | 1.896 |
| 80 | ENS | 80.00 | 66.00 | 0.080 | 0.264 | 1.847 |
| 80 | k-center | 80.00 | 59.00 | 0.082 | 0.272 | 1.867 |
| 80 | herding | 80.00 | 64.40 | 0.096 | 0.304 | 1.823 |

```json
{
  "at_least_80_percent_of_ens_every_budget": true,
  "at_least_two_pointwise_discovery_intervals_above_zero": false,
  "budgets_with_pointwise_discovery_lower_above_zero": 0,
  "candidate_to_ens_discovery_ratio": {
    "20": 0.82,
    "40": 0.8010204081632653,
    "60": 0.8453237410071942,
    "80": 0.9181818181818182
  },
  "discovery_gain_over_static": [
    -0.4,
    -1.0,
    -0.6,
    -0.4
  ],
  "effect_mae_pass": false,
  "no_observed_pareto_dominance": false,
  "pareto_dominating_baselines": [
    {
      "baseline": "static_affine_d",
      "budget": 20
    },
    {
      "baseline": "static_affine_d",
      "budget": 40
    },
    {
      "baseline": "static_affine_d",
      "budget": 60
    },
    {
      "baseline": "static_affine_d",
      "budget": 80
    },
    {
      "baseline": "ens",
      "budget": 80
    },
    {
      "baseline": "failure_mass_herding",
      "budget": 80
    }
  ],
  "pass": false,
  "pointwise_discovery_lower_95": [
    -0.8,
    -2.2,
    -2.4,
    -2.8
  ],
  "pooled_false_risk_pass": false,
  "positive_discovery_gain_every_budget": false,
  "static_comparison": {
    "false_claim_rate": {
      "pass": false,
      "proposed_minus_static": [
        0.038,
        0.052000000000000005,
        0.038,
        0.03599999999999999
      ],
      "threshold": 0.02
    },
    "mean_absolute_effect_error": {
      "pass": false,
      "proposed_minus_static": [
        2.109117295780938,
        1.6238150910323483,
        1.3815250413846167,
        1.4814815060796682
      ],
      "threshold": 0.0
    },
    "worst_group_false_claim_rate": {
      "pass": false,
      "proposed_minus_static": [
        0.05599999999999998,
        0.11199999999999996,
        0.10400000000000001,
        0.07999999999999999
      ],
      "threshold": 0.02
    }
  },
  "worst_group_false_risk_pass": false
}
```

## Formal Status

The formal gate is not evaluable because N53 outcomes were viewed when the shared-affine representation was chosen and ResComp remains 14/15. A retrospective pass can authorize only a new development preregistration.
