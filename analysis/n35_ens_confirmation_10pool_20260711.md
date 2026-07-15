# N29 Hierarchical Acquisition Summary

Runs: `10`
Model seeds: `5`
Model-pool units: `50`

Random trajectories are averaged inside each model-pool unit before hierarchical aggregation.

| Strategy | B | Discoveries (95% CI) | Repair false (95% CI) | Do-error (95% CI) | Repair ESS | Usable dominated |
|---|---:|---:|---:|---:|---:|---|
| ens | 5 | 5.00 [5.00, 5.00] | 0.295 [0.200, 0.470] | 2.938 [2.410, 4.009] | 5.00 | False |
| kcenter | 5 | 3.68 [3.18, 4.18] | 0.484 [0.440, 0.525] | 1.829 [1.648, 2.024] | 5.00 | True |
| posterior_search | 5 | 4.96 [4.88, 5.00] | 0.743 [0.702, 0.781] | 6.563 [5.083, 8.081] | 5.00 | True |
| stratified_population | 5 | 2.37 [1.89, 2.95] | 0.076 [0.061, 0.090] | 1.404 [1.335, 1.475] | 5.00 | False |
| ens | 10 | 9.98 [9.90, 10.00] | 0.316 [0.200, 0.469] | 2.690 [2.147, 3.526] | 10.00 | False |
| kcenter | 10 | 7.20 [6.48, 7.74] | 0.195 [0.110, 0.279] | 1.202 [1.088, 1.339] | 10.00 | False |
| posterior_search | 10 | 9.96 [9.88, 10.00] | 0.657 [0.568, 0.751] | 4.688 [2.549, 7.001] | 10.00 | True |
| stratified_population | 10 | 4.65 [3.77, 5.76] | 0.028 [0.020, 0.038] | 1.152 [1.101, 1.198] | 10.00 | False |
| ens | 20 | 19.98 [19.92, 20.00] | 0.357 [0.216, 0.500] | 2.543 [1.767, 3.828] | 20.00 | False |
| kcenter | 20 | 14.60 [13.34, 15.62] | 0.026 [0.004, 0.064] | 0.965 [0.938, 0.997] | 20.00 | False |
| posterior_search | 20 | 19.96 [19.88, 20.00] | 0.562 [0.458, 0.682] | 3.300 [1.677, 6.163] | 20.00 | True |
| stratified_population | 20 | 9.36 [7.72, 11.55] | 0.009 [0.006, 0.012] | 1.036 [1.009, 1.060] | 20.00 | False |
| ens | 40 | 39.92 [39.80, 40.00] | 0.304 [0.228, 0.400] | 1.560 [1.244, 2.053] | 40.00 | False |
| kcenter | 40 | 30.02 [28.12, 31.46] | 0.004 [0.002, 0.006] | 0.927 [0.907, 0.949] | 40.00 | False |
| posterior_search | 40 | 39.96 [39.88, 40.00] | 0.332 [0.248, 0.420] | 1.334 [1.179, 1.511] | 40.00 | False |
| stratified_population | 40 | 18.78 [15.57, 23.15] | 0.005 [0.003, 0.006] | 0.981 [0.958, 1.003] | 40.00 | True |

## BICD Kill Gate

Decision: **BICD not evaluated in this run**

Pareto-dominated budgets: `[]`
