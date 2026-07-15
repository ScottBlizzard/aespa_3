# N53 Effect-Correction Attainability Diagnosis

This is a post-N53 development diagnosis, not confirmatory evidence.
No N54 response was opened.

## RESCOMP

Completed cells: 14

Full-label false-label AUC: 0.966

| Source | False rate | Worst-system false | Effect MAE | Shifted trajectory RMSE |
|---|---:|---:|---:|---:|
| development_scalar_extra_trees_diagnostic_only | 0.076 | 0.209 | 1.252 | 2.053e+05 |
| direct_reader | 0.809 | 1.000 | 11756.984 | 2.360e+05 |
| full_pool_scalar_extra_trees | 0.089 | 0.263 | 1.273 | 2.053e+05 |

### Frozen N53 Selection Replay: Scalar ExtraTrees

| Strategy | B | False rate | Worst-system false | Effect MAE |
|---|---:|---:|---:|---:|
| cp_ens | 5 | 0.431 | 0.809 | 6.401 |
| cp_ens | 10 | 0.323 | 0.794 | 4.444 |
| cp_ens | 20 | 0.193 | 0.440 | 2.634 |
| cp_ens | 40 | 0.127 | 0.371 | 1.639 |
| ens | 5 | 0.676 | 1.000 | 23.132 |
| ens | 10 | 0.654 | 0.991 | 17.587 |
| ens | 20 | 0.571 | 0.991 | 16.153 |
| ens | 40 | 0.374 | 0.883 | 9.972 |
| failure_mass_herding | 5 | 0.572 | 0.991 | 13.647 |
| failure_mass_herding | 10 | 0.519 | 0.926 | 13.145 |
| failure_mass_herding | 20 | 0.511 | 0.903 | 12.255 |
| failure_mass_herding | 40 | 0.312 | 0.751 | 7.766 |
| group_kcenter | 5 | 0.443 | 0.889 | 6.691 |
| group_kcenter | 10 | 0.287 | 0.706 | 4.286 |
| group_kcenter | 20 | 0.220 | 0.537 | 2.415 |
| group_kcenter | 40 | 0.131 | 0.363 | 1.611 |

## VAR

Completed cells: 5

Full-label false-label AUC: 0.989

| Source | False rate | Worst-system false | Effect MAE | Shifted trajectory RMSE |
|---|---:|---:|---:|---:|
| development_scalar_extra_trees_diagnostic_only | 0.070 | 0.192 | 1.192 | 2.200e+08 |
| direct_reader | 0.750 | 1.000 | 64810918.739 | 2.696e+08 |
| full_pool_scalar_extra_trees | 0.070 | 0.200 | 1.152 | 2.200e+08 |

### Frozen N53 Selection Replay: Scalar ExtraTrees

| Strategy | B | False rate | Worst-system false | Effect MAE |
|---|---:|---:|---:|---:|
| cp_ens | 5 | 0.392 | 0.736 | 7.442 |
| cp_ens | 10 | 0.304 | 0.680 | 5.553 |
| cp_ens | 20 | 0.236 | 0.560 | 3.516 |
| cp_ens | 40 | 0.142 | 0.376 | 2.243 |
| ens | 5 | 0.636 | 1.000 | 13.893 |
| ens | 10 | 0.638 | 1.000 | 13.465 |
| ens | 20 | 0.618 | 1.000 | 12.695 |
| ens | 40 | 0.486 | 1.000 | 10.898 |
| failure_mass_herding | 5 | 0.564 | 1.000 | 9.924 |
| failure_mass_herding | 10 | 0.480 | 1.000 | 9.266 |
| failure_mass_herding | 20 | 0.424 | 1.000 | 7.109 |
| failure_mass_herding | 40 | 0.302 | 0.816 | 5.603 |
| group_kcenter | 5 | 0.382 | 0.664 | 7.437 |
| group_kcenter | 10 | 0.302 | 0.680 | 5.674 |
| group_kcenter | 20 | 0.196 | 0.512 | 2.995 |
| group_kcenter | 40 | 0.108 | 0.280 | 1.987 |

## Decision

The observable representation contains enough information for scalar mean-effect correction, but not for stable 40-step residual reconstruction. Development-only supervised correction is an attainability comparator and must not be counted as correction learned from selected labels. Replaying the frozen N53 selections improves absolute scalar correction, but CP-ENS still exceeds exact k-center by more than +0.02 at some budgets. N53 therefore remains PIVOT; N55 must change both the correction target and its learner-aligned terminal certificate before using fresh outcomes.
