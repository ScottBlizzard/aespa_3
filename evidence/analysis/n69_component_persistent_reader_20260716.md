# N69 Component-Persistent Reader Gate

Decision: `FAIL_N69_COMPONENT_PERSISTENT_READER`

The protocol was locked before the formal run in
`analysis/n69_component_persistent_preregister_20260716.md`.

## Part A: Single-Answer Oracle Averaging

The diagnostic information is identical for both actions, so both
reader-safe endpoint allocations are global oracles. Alternating or
randomly averaging these valid oracle outputs targets the unsafe gap.

| Reader geometry | Value |
|---|---:|
| Left component right edge | 0.0149870235 |
| Right component left edge | 0.9720403354 |
| Risk at q=0 | 0.049015 |
| Risk at q=1 | 0.030863 |
| Risk at q=1/2 | 0.900922 |

| L | Policy | Repeats | Mean q1 | Reader safe (95% Wilson) | E[tau]/L | 1/I | ID errors |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | alternating_oracle | 20000 | 0.500000 | 0.0000 [0.0000, 0.0002] | 0.443810 | 0.377359 | 0 |
| 10 | iid_oracle | 20000 | 0.500775 | 0.1063 [0.1021, 0.1106] | 0.443810 | 0.377359 | 0 |
| 10 | sticky_left | 20000 | 0.000000 | 1.0000 [0.9998, 1.0000] | 0.443810 | 0.377359 | 0 |
| 10 | sticky_right | 20000 | 1.000000 | 1.0000 [0.9998, 1.0000] | 0.443810 | 0.377359 | 0 |
| 30 | alternating_oracle | 15000 | 0.541620 | 0.0000 [0.0000, 0.0003] | 0.406991 | 0.377359 | 0 |
| 30 | iid_oracle | 15000 | 0.500049 | 0.0009 [0.0005, 0.0015] | 0.406991 | 0.377359 | 0 |
| 30 | sticky_left | 15000 | 0.000000 | 1.0000 [0.9997, 1.0000] | 0.406991 | 0.377359 | 0 |
| 30 | sticky_right | 15000 | 1.000000 | 1.0000 [0.9997, 1.0000] | 0.406991 | 0.377359 | 0 |
| 100 | alternating_oracle | 10000 | 0.500000 | 0.0000 [0.0000, 0.0004] | 0.377906 | 0.377359 | 0 |
| 100 | iid_oracle | 10000 | 0.498952 | 0.0000 [0.0000, 0.0004] | 0.377906 | 0.377359 | 0 |
| 100 | sticky_left | 10000 | 0.000000 | 1.0000 [0.9996, 1.0000] | 0.377906 | 0.377359 | 0 |
| 100 | sticky_right | 10000 | 1.000000 | 1.0000 [0.9996, 1.0000] | 0.377906 | 0.377359 | 0 |
| 300 | alternating_oracle | 6000 | 0.500000 | 0.0000 [0.0000, 0.0006] | 0.377850 | 0.377359 | 0 |
| 300 | iid_oracle | 6000 | 0.499556 | 0.0000 [0.0000, 0.0006] | 0.377850 | 0.377359 | 0 |
| 300 | sticky_left | 6000 | 0.000000 | 1.0000 [0.9994, 1.0000] | 0.377850 | 0.377359 | 0 |
| 300 | sticky_right | 6000 | 1.000000 | 1.0000 [0.9994, 1.0000] | 0.377850 | 0.377359 | 0 |
| 1000 | alternating_oracle | 3000 | 0.500000 | 0.0000 [0.0000, 0.0013] | 0.377741 | 0.377359 | 0 |
| 1000 | iid_oracle | 3000 | 0.498423 | 0.0000 [0.0000, 0.0013] | 0.377741 | 0.377359 | 0 |
| 1000 | sticky_left | 3000 | 0.000000 | 1.0000 [0.9987, 1.0000] | 0.377741 | 0.377359 | 0 |
| 1000 | sticky_right | 3000 | 1.000000 | 1.0000 [0.9987, 1.0000] | 0.377741 | 0.377359 | 0 |

## Part B: Adaptive Component Persistence

The two environments prefer opposite reader components. The
ID-only control can cross the likelihood boundary while the
retained warm-up and transition records still make the reader
unsafe; the joint policy waits for direct full-record safety.

| Env | L | Policy | Repeats | Safe (95% Wilson) | Mean q1 | E[tau]/L | Oracle | Guard/L | Switches | ID errors |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 10 | component_id_only | 20000 | 0.0000 [0.0000, 0.0002] | 0.804517 | 0.813290 | 0.619401 | 0.000000 | 1.055 | 0 |
| 0 | 10 | component_joint | 20000 | 1.0000 [0.9998, 1.0000] | 0.972067 | 5.820315 | 0.619401 | 5.003985 | 1.071 | 0 |
| 0 | 10 | oracle_joint | 20000 | 1.0000 [0.9998, 1.0000] | 0.972079 | 3.622935 | 0.619401 | 2.840830 | 0.000 | 0 |
| 0 | 30 | component_id_only | 15000 | 0.0112 [0.0096, 0.0130] | 0.922501 | 0.690504 | 0.619401 | 0.000000 | 1.104 | 0 |
| 0 | 30 | component_joint | 15000 | 1.0000 [0.9997, 1.0000] | 0.972139 | 1.957516 | 0.619401 | 1.268544 | 1.092 | 0 |
| 0 | 30 | oracle_joint | 15000 | 1.0000 [0.9997, 1.0000] | 0.972190 | 1.212691 | 0.619401 | 0.536289 | 0.000 | 0 |
| 0 | 100 | component_id_only | 10000 | 0.7688 [0.7604, 0.7770] | 0.974955 | 0.639484 | 0.619401 | 0.000000 | 1.102 | 0 |
| 0 | 100 | component_joint | 10000 | 1.0000 [0.9996, 1.0000] | 0.980590 | 0.777564 | 0.619401 | 0.138063 | 1.102 | 0 |
| 0 | 100 | oracle_joint | 10000 | 1.0000 [0.9996, 1.0000] | 0.983792 | 0.636132 | 0.619401 | 0.000047 | 0.000 | 0 |
| 0 | 300 | component_id_only | 6000 | 0.9675 [0.9627, 0.9717] | 0.991256 | 0.626810 | 0.619401 | 0.000000 | 1.079 | 0 |
| 0 | 300 | component_joint | 6000 | 1.0000 [0.9994, 1.0000] | 0.991797 | 0.639142 | 0.619401 | 0.012564 | 1.079 | 0 |
| 0 | 300 | oracle_joint | 6000 | 1.0000 [0.9994, 1.0000] | 0.994613 | 0.625417 | 0.619401 | 0.000000 | 0.000 | 0 |
| 0 | 1000 | component_id_only | 3000 | 1.0000 [0.9987, 1.0000] | 0.997396 | 0.620480 | 0.619401 | 0.000000 | 1.077 | 0 |
| 0 | 1000 | component_joint | 3000 | 1.0000 [0.9987, 1.0000] | 0.997396 | 0.620480 | 0.619401 | 0.000000 | 1.077 | 0 |
| 0 | 1000 | oracle_joint | 3000 | 1.0000 [0.9987, 1.0000] | 0.998382 | 0.619944 | 0.619401 | 0.000000 | 0.000 | 0 |
| 1 | 10 | component_id_only | 20000 | 0.0000 [0.0000, 0.0002] | 0.240941 | 0.855850 | 0.619401 | 0.000000 | 1.564 | 0 |
| 1 | 10 | component_joint | 20000 | 1.0000 [0.9998, 1.0000] | 0.014997 | 14.254935 | 0.619401 | 13.397860 | 1.560 | 0 |
| 1 | 10 | oracle_joint | 20000 | 1.0000 [0.9998, 1.0000] | 0.014995 | 6.719535 | 0.619401 | 5.930575 | 0.000 | 0 |
| 1 | 30 | component_id_only | 15000 | 0.0000 [0.0000, 0.0003] | 0.099357 | 0.701333 | 0.619401 | 0.000000 | 1.564 | 0 |
| 1 | 30 | component_joint | 15000 | 1.0000 [0.9997, 1.0000] | 0.014982 | 4.759778 | 0.619401 | 4.058382 | 1.551 | 0 |
| 1 | 30 | oracle_joint | 15000 | 1.0000 [0.9997, 1.0000] | 0.014984 | 2.241540 | 0.619401 | 1.563362 | 0.000 | 0 |
| 1 | 100 | component_id_only | 10000 | 0.1679 [0.1607, 0.1754] | 0.032585 | 0.643777 | 0.619401 | 0.000000 | 1.524 | 0 |
| 1 | 100 | component_joint | 10000 | 1.0000 [0.9996, 1.0000] | 0.014681 | 1.432442 | 0.619401 | 0.789238 | 1.524 | 0 |
| 1 | 100 | oracle_joint | 10000 | 1.0000 [0.9996, 1.0000] | 0.014267 | 0.708017 | 0.619401 | 0.071705 | 0.000 | 0 |
| 1 | 300 | component_id_only | 6000 | 0.7750 [0.7643, 0.7854] | 0.011356 | 0.628679 | 0.619401 | 0.000000 | 1.561 | 0 |
| 1 | 300 | component_joint | 6000 | 1.0000 [0.9994, 1.0000] | 0.009217 | 0.719768 | 0.619401 | 0.091928 | 1.561 | 0 |
| 1 | 300 | oracle_joint | 6000 | 1.0000 [0.9994, 1.0000] | 0.005381 | 0.626166 | 0.619401 | 0.000000 | 0.000 | 0 |
| 1 | 1000 | component_id_only | 3000 | 0.9897 [0.9854, 0.9927] | 0.003372 | 0.621409 | 0.619401 | 0.000000 | 1.512 | 0 |
| 1 | 1000 | component_joint | 3000 | 1.0000 [0.9987, 1.0000] | 0.003344 | 0.622757 | 0.619401 | 0.001212 | 1.512 | 0 |
| 1 | 1000 | oracle_joint | 3000 | 1.0000 [0.9987, 1.0000] | 0.001616 | 0.620897 | 0.619401 | 0.000000 | 0.000 | 0 |

## Locked Gates

### Part A

| Gate | Pass |
|---|---|
| `disconnected_reader_geometry` | `True` |
| `sticky_endpoint_wilson_lower_at_least_0_998` | `True` |
| `averaged_oracle_wilson_upper_at_most_0_005` | `True` |
| `alternating_fraction_between_0_49_and_0_51` | `False` |
| `all_policies_share_identical_mean_stopping_time` | `True` |
| `endpoint_rate_within_0_02_of_exact_coefficient` | `True` |

### Part B

| Gate | Pass |
|---|---|
| `joint_policies_never_release_unsafe_reader` | `True` |
| `id_only_L30_wilson_upper_below_0_02` | `True` |
| `component_joint_L1000_wilson_lower_at_least_0_998` | `True` |
| `component_joint_L1000_rate_within_2_percent` | `True` |
| `component_joint_L1000_ends_in_correct_component` | `True` |
| `normalized_guard_delay_shrinks` | `True` |
| `mean_component_switches_below_3` | `True` |
| `endpoint_rate_closer_to_oracle_than_L30` | `True` |

## Interpretation

Part A is the structural counterexample: standard averaging of
valid global oracle allocations can fail once a mandatory fitted
reader disconnects the single-answer oracle set. Part B shows why
complete-record retention needs a release guard during component
transitions, and checks that this finite delay is lower order.

This evidence does not claim novelty for GLR stopping, tracking,
Sticky Track-and-Stop, or constrained bandits. The candidate new
object is component persistence plus a no-deletion reader guard in
a single-answer problem with reader-induced disconnected oracles.

## Reproduction

```powershell
python scripts/run_n69_component_persistent_reader.py
python -m pytest src/test_component_sticky_reader.py -q
```
