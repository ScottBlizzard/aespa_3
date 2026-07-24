# N67 Large-Boundary Reader-Safety Experiment

Decision: `PASS_N67_LARGE_BOUNDARY_READER_SAFETY`

Protocol was locked before execution in
`analysis/n67_large_boundary_reader_safety_preregister_20260716.md`.
This is finite synthetic evidence for the named paired family, not a
proof or a general downstream-aware acquisition benchmark.

| L | Policy | q_h | Repeats | Reader safe (95% Wilson) | Mean risk (SE) | E[tau]/L | 1/I(q) | Wald audit | ID errors |
|---:|---|---:|---:|---:|---:|---:|---:|---|---:|
| 10 | diagonal | 0.029177 | 20000 | 0.7059 [0.6996, 0.7122] | 0.202736 (0.001349) | 1.260505 | 1.130164 | True | 0 |
| 10 | fixed_interior | 0.050000 | 20000 | 0.6349 [0.6282, 0.6415] | 0.244133 (0.001659) | 1.209775 | 1.083791 | True | 0 |
| 10 | boundary | 0.066667 | 20000 | 0.5800 [0.5732, 0.5869] | 0.282217 (0.001915) | 1.173100 | 1.049328 | True | 0 |
| 10 | low_only | 0.000000 | 20000 | 0.8123 [0.8068, 0.8176] | 0.151950 (0.000989) | 1.333790 | 1.202246 | True | 1 |
| 100 | diagonal | 0.045585 | 12000 | 0.6880 [0.6797, 0.6962] | 0.219224 (0.000678) | 1.101277 | 1.093303 | True | 0 |
| 100 | fixed_interior | 0.050000 | 12000 | 0.6576 [0.6490, 0.6660] | 0.226247 (0.000693) | 1.092447 | 1.083791 | True | 0 |
| 100 | boundary | 0.066667 | 12000 | 0.5238 [0.5148, 0.5327] | 0.251914 (0.000763) | 1.060309 | 1.049328 | True | 0 |
| 100 | low_only | 0.000000 | 12000 | 0.9422 [0.9378, 0.9462] | 0.157977 (0.000509) | 1.215522 | 1.202246 | True | 0 |
| 1000 | diagonal | 0.054811 | 6000 | 0.7595 [0.7485, 0.7701] | 0.232845 (0.000326) | 1.074317 | 1.073611 | True | 0 |
| 1000 | fixed_interior | 0.050000 | 6000 | 0.8440 [0.8346, 0.8530] | 0.225341 (0.000315) | 1.084507 | 1.083791 | True | 0 |
| 1000 | boundary | 0.066667 | 6000 | 0.5130 [0.5003, 0.5256] | 0.249919 (0.000347) | 1.049725 | 1.049328 | True | 0 |
| 1000 | low_only | 0.000000 | 6000 | 1.0000 [0.9994, 1.0000] | 0.159628 (0.000235) | 1.202833 | 1.202246 | True | 0 |
| 10000 | diagonal | 0.060000 | 3000 | 0.8910 [0.8793, 0.9017] | 0.240019 (0.000148) | 1.062767 | 1.062846 | True | 0 |
| 10000 | fixed_interior | 0.050000 | 3000 | 1.0000 [0.9987, 1.0000] | 0.225639 (0.000141) | 1.084196 | 1.083791 | True | 0 |
| 10000 | boundary | 0.066667 | 3000 | 0.4957 [0.4778, 0.5136] | 0.250218 (0.000152) | 1.049691 | 1.049328 | True | 0 |
| 10000 | low_only | 0.000000 | 3000 | 1.0000 [0.9987, 1.0000] | 0.159950 (0.000108) | 1.202255 | 1.202246 | True | 0 |
| 100000 | diagonal | 0.062918 | 1200 | 0.9842 [0.9754, 0.9898] | 0.244437 (0.000077) | 1.056908 | 1.056887 | True | 0 |
| 100000 | fixed_interior | 0.050000 | 1200 | 1.0000 [0.9968, 1.0000] | 0.225580 (0.000071) | 1.083808 | 1.083791 | True | 0 |
| 100000 | boundary | 0.066667 | 1200 | 0.5225 [0.4942, 0.5506] | 0.249867 (0.000079) | 1.049310 | 1.049328 | True | 0 |
| 100000 | low_only | 0.000000 | 1200 | 1.0000 [0.9968, 1.0000] | 0.160031 (0.000051) | 1.202331 | 1.202246 | True | 0 |

## Locked Gates

| Gate | Pass |
|---|---|
| `all_wald_audits` | `True` |
| `diagonal_endpoint_wilson_lower_at_least_0_95` | `True` |
| `diagonal_endpoint_separates_boundary` | `True` |
| `fixed_interior_wilson_lower_at_least_0_99_from_10000` | `True` |
| `low_only_wilson_lower_at_least_0_99_from_1000` | `True` |
| `boundary_endpoint_wilson_contains_half` | `True` |
| `endpoint_interior_mean_risks_pass_five_se` | `True` |
| `diagonal_endpoint_rate_within_0_02_of_viable_coefficient` | `True` |

## Interpretation

At `L=100000`, the diagonal schedule has reader-safe frequency
`0.9842` with 95% Wilson interval `[0.9754, 0.9898]`, whereas the no-margin boundary control has `[0.4942, 0.5506]`.
The endpoint comparison is the predeclared finite signature of
vanishing but positive interior slack. It does not replace the
Ville, Wald, and martingale arguments in the theorem.

Observed identification errors are descriptive only because
Monte Carlo cannot resolve `exp(-L)` at these boundaries.

## Reproduction

```powershell
python scripts/run_n67_large_boundary_reader_safety.py
python -m pytest src/test_finite_paired_sprt.py -q
```
