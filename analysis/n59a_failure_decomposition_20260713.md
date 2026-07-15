# N59A Estimation--Selection Failure Decomposition

Status: viewed-N53 diagnosis only; no fresh data authorized.

## Candidate Minus Static Effect MAE

| Reader | Readout | B20 | B40 | B60 | B80 | All gates |
|---|---|---:|---:|---:|---:|---|
| rescomp | all_selected_ridge | +0.147 | +0.209 | +0.039 | +0.034 | False |
| rescomp | all_selected_ols | +0.161 | +0.128 | +0.053 | +0.013 | False |
| rescomp | w_ridge | -2.883 | -1.717 | -0.680 | -0.559 | False |
| rescomp | w_ols | +0.141 | +0.133 | +0.663 | +0.478 | False |
| var | all_selected_ridge | +0.049 | -0.017 | -0.017 | -0.046 | False |
| var | all_selected_ols | -0.277 | +0.099 | -0.042 | -0.055 | False |
| var | w_ridge | -0.159 | -0.356 | -0.170 | -0.013 | False |
| var | w_ols | -0.183 | -0.351 | -0.159 | -0.005 | False |

## Selection Swaps

| Reader | B | Swaps | Candidate-only failure rate | Static-only failure rate | Discovery difference |
|---|---:|---:|---:|---:|---:|
| rescomp | 20 | 7.29 | 0.901 | 0.798 | +0.714 |
| rescomp | 40 | 13.43 | 0.884 | 0.720 | +1.857 |
| rescomp | 60 | 17.43 | 0.882 | 0.725 | +2.571 |
| rescomp | 80 | 14.29 | 0.859 | 0.743 | +1.714 |
| var | 20 | 10.20 | 0.739 | 0.778 | -0.400 |
| var | 40 | 16.60 | 0.682 | 0.749 | -1.000 |
| var | 60 | 18.40 | 0.647 | 0.675 | -0.600 |
| var | 80 | 14.80 | 0.616 | 0.656 | -0.400 |

## Decision

`PIVOT_BOTH_ESTIMATOR_AND_SELECTOR`

N59A is diagnostic. No row rescues N58 or opens the old N54 reserve.
