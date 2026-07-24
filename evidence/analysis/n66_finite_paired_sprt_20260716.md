# N66 Finite Paired-SPRT Illustration

Decision: `PASS_N66_FINITE_PAIRED_SPRT`

Locked model: `delta_h=0.05`, `delta_l=0.20`, `rho=0.25`,
with `20000` symmetric-environment repetitions per cell.
The viable interior policy fixes `q_h=0.05`; it is not tuned on the
simulation output.

For target errors below the Monte Carlo resolution floor, the exact
Ville guarantee remains operative but the observed zero-error count is
not presented as empirical validation of a rare-event probability.

| Target error | Policy | q_h | Observed error | Error evidence | Mean queries | E[tau]/log(1/delta) | Mean terminal risk | Population risk | Wald audit |
|---:|---|---:|---:|---|---:|---:|---:|---:|---|
| 0.1 | high_only | 1.000 | 0.0504 | ville_and_monte_carlo | 1.000 | 0.434 | 3.798 | 3.610 | True |
| 0.1 | low_only | 0.000 | 0.0602 | ville_and_monte_carlo | 2.928 | 1.272 | 0.304 | 0.160 | True |
| 0.1 | viable_interior | 0.050 | 0.0574 | ville_and_monte_carlo | 2.764 | 1.200 | 0.546 | 0.226 | True |
| 0.03 | high_only | 1.000 | 0.0028 | ville_and_monte_carlo | 2.211 | 0.631 | 3.819 | 3.610 | True |
| 0.03 | low_only | 0.000 | 0.0171 | ville_and_monte_carlo | 4.834 | 1.379 | 0.187 | 0.160 | True |
| 0.03 | viable_interior | 0.050 | 0.0133 | ville_and_monte_carlo | 4.510 | 1.286 | 0.321 | 0.226 | True |
| 0.01 | high_only | 1.000 | 0.0025 | ville_and_monte_carlo | 2.210 | 0.480 | 3.818 | 3.610 | True |
| 0.01 | low_only | 0.000 | 0.0043 | ville_and_monte_carlo | 6.571 | 1.427 | 0.155 | 0.160 | True |
| 0.01 | viable_interior | 0.050 | 0.0029 | ville_and_monte_carlo | 6.093 | 1.323 | 0.274 | 0.226 | True |
| 0.003 | high_only | 1.000 | 0.0022 | ville_and_monte_carlo | 2.207 | 0.380 | 3.822 | 3.610 | True |
| 0.003 | low_only | 0.000 | 0.0007 | ville_and_monte_carlo | 8.291 | 1.427 | 0.149 | 0.160 | True |
| 0.003 | viable_interior | 0.050 | 0.0008 | ville_and_monte_carlo | 7.639 | 1.315 | 0.267 | 0.226 | True |
| 0.001 | high_only | 1.000 | 0.0002 | ville_and_monte_carlo | 3.337 | 0.483 | 3.780 | 3.610 | True |
| 0.001 | low_only | 0.000 | 0.0011 | ville_and_monte_carlo | 8.272 | 1.197 | 0.149 | 0.160 | True |
| 0.001 | viable_interior | 0.050 | 0.0008 | ville_and_monte_carlo | 7.643 | 1.106 | 0.255 | 0.226 | True |
| 0.0001 | high_only | 1.000 | 0.0000 | ville_only_monte_carlo_underpowered | 4.433 | 0.481 | 3.760 | 3.610 | True |
| 0.0001 | low_only | 0.000 | 0.0000 | ville_only_monte_carlo_underpowered | 11.695 | 1.270 | 0.152 | 0.160 | True |
| 0.0001 | viable_interior | 0.050 | 0.0001 | ville_only_monte_carlo_underpowered | 10.711 | 1.163 | 0.244 | 0.226 | True |
| 1e-05 | high_only | 1.000 | 0.0000 | ville_only_monte_carlo_underpowered | 4.454 | 0.387 | 3.749 | 3.610 | True |
| 1e-05 | low_only | 0.000 | 0.0000 | ville_only_monte_carlo_underpowered | 14.973 | 1.301 | 0.152 | 0.160 | True |
| 1e-05 | viable_interior | 0.050 | 0.0000 | ville_only_monte_carlo_underpowered | 13.739 | 1.193 | 0.236 | 0.226 | True |
| 1e-06 | high_only | 1.000 | 0.0000 | ville_only_monte_carlo_underpowered | 5.552 | 0.402 | 3.737 | 3.610 | True |
| 1e-06 | low_only | 0.000 | 0.0000 | ville_only_monte_carlo_underpowered | 16.811 | 1.217 | 0.156 | 0.160 | True |
| 1e-06 | viable_interior | 0.050 | 0.0000 | ville_only_monte_carlo_underpowered | 15.265 | 1.105 | 0.235 | 0.226 | True |

## Locked robustness grid

- Infeasible cells: `21`
- Strict-tax cells: `51`
- No-tax cells: `9`

The grid crosses three high-channel errors, three low-channel
errors, and nine reader thresholds. All three regimes occur, so
the canonical separation is not the only feasible grid cell.

## Reproduction

```powershell
python scripts/run_n66_finite_paired_sprt.py
python -m pytest src/test_finite_paired_sprt.py -q
```
