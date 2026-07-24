# N70 Phase-Balanced Oracle-Averaging Gate

Decision: `PASS_N70_PHASE_BALANCED_ORACLE_AVERAGING`

This is the preregistered post-diagnostic check defined in
`analysis/n70_phase_balanced_oracle_preregister_20260716.md`.
N69 remains formally failed because this run cannot retroactively
repair its fixed-phase balance gate.

| L | Policy | Repeats | Mean q1 | Safe (95% Wilson) | Mean risk | E[tau]/L | 1/I |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | phase_balanced_oracle | 20000 | 0.500000 | 0.0000 [0.0000, 0.0002] | 0.900922 | 0.444400 | 0.377359 |
| 10 | iid_oracle | 20000 | 0.500495 | 0.1069 [0.1027, 0.1113] | 0.746065 | 0.444400 | 0.377359 |
| 10 | sticky_left | 20000 | 0.000000 | 1.0000 [0.9998, 1.0000] | 0.049015 | 0.444400 | 0.377359 |
| 10 | sticky_right | 20000 | 1.000000 | 1.0000 [0.9998, 1.0000] | 0.030863 | 0.444400 | 0.377359 |
| 30 | phase_balanced_oracle | 15000 | 0.499977 | 0.0000 [0.0000, 0.0003] | 0.897979 | 0.407902 | 0.377359 |
| 30 | iid_oracle | 15000 | 0.500920 | 0.0008 [0.0005, 0.0014] | 0.858905 | 0.407902 | 0.377359 |
| 30 | sticky_left | 15000 | 0.000000 | 1.0000 [0.9997, 1.0000] | 0.049015 | 0.407902 | 0.377359 |
| 30 | sticky_right | 15000 | 1.000000 | 1.0000 [0.9997, 1.0000] | 0.030863 | 0.407902 | 0.377359 |
| 100 | phase_balanced_oracle | 10000 | 0.500000 | 0.0000 [0.0000, 0.0004] | 0.900922 | 0.377822 | 0.377359 |
| 100 | iid_oracle | 10000 | 0.500686 | 0.0000 [0.0000, 0.0004] | 0.888904 | 0.377822 | 0.377359 |
| 100 | sticky_left | 10000 | 0.000000 | 1.0000 [0.9996, 1.0000] | 0.049015 | 0.377822 | 0.377359 |
| 100 | sticky_right | 10000 | 1.000000 | 1.0000 [0.9996, 1.0000] | 0.030863 | 0.377822 | 0.377359 |
| 300 | phase_balanced_oracle | 6000 | 0.500000 | 0.0000 [0.0000, 0.0006] | 0.900922 | 0.377550 | 0.377359 |
| 300 | iid_oracle | 6000 | 0.501088 | 0.0000 [0.0000, 0.0006] | 0.896925 | 0.377550 | 0.377359 |
| 300 | sticky_left | 6000 | 0.000000 | 1.0000 [0.9994, 1.0000] | 0.049015 | 0.377550 | 0.377359 |
| 300 | sticky_right | 6000 | 1.000000 | 1.0000 [0.9994, 1.0000] | 0.030863 | 0.377550 | 0.377359 |
| 1000 | phase_balanced_oracle | 3000 | 0.500000 | 0.0000 [0.0000, 0.0013] | 0.900922 | 0.377805 | 0.377359 |
| 1000 | iid_oracle | 3000 | 0.500182 | 0.0000 [0.0000, 0.0013] | 0.899802 | 0.377805 | 0.377359 |
| 1000 | sticky_left | 3000 | 0.000000 | 1.0000 [0.9987, 1.0000] | 0.049015 | 0.377805 | 0.377359 |
| 1000 | sticky_right | 3000 | 1.000000 | 1.0000 [0.9987, 1.0000] | 0.030863 | 0.377805 | 0.377359 |

## Locked Gates

| Gate | Pass |
|---|---|
| `disconnected_reader_geometry` | `True` |
| `sticky_endpoint_wilson_lower_at_least_0_998` | `True` |
| `averaged_oracle_wilson_upper_at_most_0_005` | `True` |
| `phase_balanced_fraction_between_0_49_and_0_51` | `True` |
| `all_policies_share_identical_mean_stopping_time` | `True` |
| `endpoint_rate_within_0_02_of_exact_coefficient` | `True` |
| `phase_balanced_has_zero_safe_releases` | `True` |

## Interpretation

Balancing the starting phase removes the odd-boundary allocation
bias while leaving the substantive result unchanged: valid
endpoint oracles remain reader-safe, but their cumulative average
lies in the unsafe gap despite identical diagnostic stopping time.

## Reproduction

```powershell
python scripts/run_n70_phase_balanced_oracle_gate.py
python -m pytest src/test_component_sticky_reader.py -q
```
