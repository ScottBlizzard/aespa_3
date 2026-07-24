# N72 Append-Only Transition Debt

Decision: `PASS_N72_APPEND_ONLY_TRANSITION_DEBT`

The protocol and all 12 gates were locked before the formal run in
`analysis/n72_append_only_transition_debt_preregister_20260716.md`.

## Directional Geometry

| Quantity | Value |
|---|---:|
| Left component right edge | 0.014987023513 |
| Right component left edge | 0.972040335353 |
| Midpoint to right debt | 16.882904045 |
| Midpoint to left debt | 32.362194939 |
| Left/right debt ratio | 1.916861865 |

## Exact Integer Audit

| n old | Direction | Real debt | First integer | q before | q at entry | Risk before | Risk at entry |
|---:|---|---:|---:|---:|---:|---:|---:|
| 20 | mid_to_right | 337.658081 | 338 | 0.971988796 | 0.972067039 | 0.100199141 | 0.099896868 |
| 20 | mid_to_left | 647.243899 | 648 | 0.014992504 | 0.014970060 | 0.100030433 | 0.099905824 |
| 50 | mid_to_right | 844.145202 | 845 | 0.972035794 | 0.972067039 | 0.100017542 | 0.099896868 |
| 50 | mid_to_left | 1618.109747 | 1619 | 0.014988010 | 0.014979029 | 0.100005476 | 0.099955614 |
| 100 | mid_to_right | 1688.290404 | 1689 | 0.972035794 | 0.972051425 | 0.100017542 | 0.099957166 |
| 100 | mid_to_left | 3236.219494 | 3237 | 0.014988010 | 0.014983518 | 0.100005476 | 0.099980536 |

## Noisy Full-Record Release Audit

| n old | Direction | Repeats | Structural | Mean release | Relative excess | MC SE / mean | Cap hits |
|---:|---|---:|---:|---:|---:|---:|---:|
| 20 | mid_to_right | 8000 | 338 | 342.983 | 1.4742% | 0.0236% | 0 |
| 20 | mid_to_left | 8000 | 648 | 655.273 | 1.1223% | 0.0183% | 0 |
| 50 | mid_to_right | 5000 | 845 | 852.578 | 0.8968% | 0.0186% | 0 |
| 50 | mid_to_left | 5000 | 1619 | 1630.337 | 0.7002% | 0.0145% | 0 |
| 100 | mid_to_right | 3000 | 1689 | 1699.819 | 0.6405% | 0.0172% | 0 |
| 100 | mid_to_left | 3000 | 3237 | 3253.263 | 0.5024% | 0.0133% | 0 |

## Locked Gates

| Gate | Pass |
|---|---|
| `1_midpoint_unsafe_and_endpoints_safe` | `True` |
| `2_predicted_integer_is_first_component_entry` | `True` |
| `3_predicted_integer_is_first_deterministic_safe_entry` | `True` |
| `4_directional_debts_exceed_locked_magnitudes` | `True` |
| `5_left_right_debt_ratio_in_locked_interval` | `True` |
| `6_no_repetition_hits_locked_addition_cap` | `True` |
| `7_every_release_is_aligned_and_reader_safe` | `True` |
| `8_every_release_respects_structural_minimum` | `True` |
| `9_n100_reader_only_excess_below_15_percent` | `True` |
| `10_relative_excess_decreases_from_n20_to_n100` | `True` |
| `11_n100_mean_left_right_release_ratio_in_locked_interval` | `True` |
| `12_relative_monte_carlo_se_below_1_percent` | `True` |

## Interpretation

The structural count is the exact no-deletion cost of aligning
the retained empirical mixture with a selected viable reader
component. Direct empirical-risk evaluation can add a finite
reader-only delay under noisy correction targets, but cannot
release before the structural component-entry count.

The coefficient itself is not presented as new: minimum mixture
proportions are classical. The candidate contribution is its
operational coupling to complete-record reuse, disconnected
reader components, and a component-aligned release guard.

## Reproduction

```powershell
python scripts/run_n72_append_only_transition_debt.py
python -m pytest src/test_append_only_transition_debt.py -q
```
