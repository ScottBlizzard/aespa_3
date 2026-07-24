# N68 Finite-Terminal Attainability Gate

Decision: `PASS_N68_FINITE_ATTAINABILITY`

The protocol was locked before the formal run in
`analysis/n68_finite_attainability_preregister_20260716.md`.
This gate tests a theorem-level obstruction: finite stopped action
frequencies are rational, whereas population optimization ranges over
the full simplex.

## Exact Witness

| Quantity | Value |
|---|---:|
| Isolated viable fraction | 0.000339209675534 |
| Reader threshold | 0.048971239155318 |
| Attainable component left edge | 0.987328311150252 |
| Population viable information | 2.649378324 |
| Finitely attainable information | 0.854816515 |
| Characteristic-time inflation | 3.099353x |

The stationary cubic reduces modulo 17 to
`q^3 + 3 q^2 + 13 q + 2`, which has no root in `F_17`.
It is therefore irreducible over the rationals; the isolated root is
irrational and no finite action-count ratio can equal it.

## Nearest Finite Allocations

| Denominator | Nearest q | Distance | Risk excess | Safe |
|---:|---:|---:|---:|---|
| 100 | 0.0000000000 | 3.392e-04 | 4.356e-05 | False |
| 1000 | 0.0000000000 | 3.392e-04 | 4.356e-05 | False |
| 10000 | 0.0003000000 | 3.921e-05 | 5.760e-07 | False |
| 100000 | 0.0003400000 | 7.903e-07 | 2.337e-10 | False |

## Safe Block-SPRT

| L | Repeats | Block | q | Risk | E[tau]/L | 1/I(q) | Relative error | ID errors |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10000 | 12000 | 100 | 0.990000000 | 0.042584260 | 1.181563 | 1.176528 | 0.0043 | 0 |
| 30000 | 8000 | 174 | 0.988505747 | 0.046026292 | 1.175699 | 1.172779 | 0.0025 | 0 |
| 100000 | 4000 | 317 | 0.987381703 | 0.048833506 | 1.171512 | 1.169975 | 0.0013 | 0 |

## Locked Gates

| Gate | Pass |
|---|---|
| `stationary_polynomial_irreducible_mod_17` | `True` |
| `isolated_stationary_residual_below_1e_minus_7` | `True` |
| `all_audited_nearest_rationals_are_unsafe` | `True` |
| `strict_characteristic_time_inflation_above_3` | `True` |
| `all_block_checkpoints_are_reader_safe` | `True` |
| `all_block_allocations_lie_in_attainable_component` | `True` |
| `all_rate_errors_below_5_percent` | `True` |
| `largest_boundary_rate_closer_to_attainable_than_population` | `True` |
| `zero_observed_identification_errors_descriptive_only` | `True` |

## Interpretation

The naive population optimum is reader-safe as a real-valued
mixture but cannot be the empirical frequency of any finite
stopped experiment. The safe block test instead approaches the
right viable component and matches its information coefficient.
This establishes a finite-attainability correction to the general
reader interface; it does not alter the paired linear theorem,
whose viable interval is rationally dense.

Observed identification errors are descriptive only. The
two-sided likelihood-ratio martingale gives the analytic
`exp(-L)` error guarantee even when inspected only at block
checkpoints.

## Reproduction

```powershell
python scripts/run_n68_finite_attainability_gate.py
python -m pytest src/test_finite_attainability.py -q
```
