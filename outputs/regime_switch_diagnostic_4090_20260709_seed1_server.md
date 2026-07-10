# Regime-Switch Repair Diagnostic: regime_switch_diagnostic_4090_20260709_seed1_server

## Configuration

- budgets: [0, 5, 10, 20, 40, 80]
- selection strategies: ['random', 'acst', 'effect']
- random repeats: 3
- test seeds: [160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219]
- final LOTO next-step MSE: 0.083865
- final in-family next-step MSE: 0.140545

## Summary

| Condition | Selection | Budget | Model | N | DoErr | EffectErr | False | PredEffect | FailureMode |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| in_family_full | full_family | 160 | pooled_transformer_direct | 60 | 9.4260 | 9.1777 | 1.000 | 0.5190 | magnitude_failure |
| in_family_full | full_family | 160 | pooled_transformer_probe_gated | 60 | 1.9699 | 1.5677 | 0.000 | 9.6908 | ok |
| in_family_full | full_family | 160 | pooled_transformer_probe_ridge | 60 | 2.3098 | 1.7340 | 0.017 | 9.8626 | ok |
| loto_no_regime_labels | none | 0 | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 | 9.6968 | ok |
| loto_no_regime_labels | none | 0 | pooled_transformer_direct | 60 | 9.8310 | 9.4869 | 1.000 | 0.2099 | magnitude_failure |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_gated | 60 | 10.0395 | 9.6968 | 1.000 | 0.0000 | missed_large_effect |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_ridge | 60 | 10.0310 | 9.6885 | 1.000 | 0.0083 | missed_large_effect |
| loto_no_regime_labels | none | 0 | ridge_var_lag12 | 60 | 9.3820 | 9.1047 | 1.000 | 0.5920 | magnitude_failure |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_gated | 60 | 5.6830 | 5.3354 | 0.217 | 4.4025 | ok |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_ridge | 60 | 4.6333 | 4.3621 | 0.117 | 5.6780 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_gated | 60 | 5.0017 | 4.6762 | 0.200 | 5.2364 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_ridge | 60 | 4.2068 | 3.9384 | 0.083 | 6.3685 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_gated | 60 | 3.8347 | 3.4717 | 0.100 | 6.8039 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_ridge | 60 | 3.5438 | 3.1783 | 0.083 | 7.6531 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_gated | 60 | 3.3544 | 2.9726 | 0.033 | 7.4637 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_ridge | 60 | 3.3359 | 2.9181 | 0.017 | 7.9287 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_gated | 60 | 2.8507 | 2.4258 | 0.000 | 8.0578 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_ridge | 60 | 3.2479 | 2.7185 | 0.000 | 8.4242 | ok |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_gated | 60 | 7.9601 | 7.6065 | 0.633 | 2.1181 | missed_large_effect |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_ridge | 60 | 7.1755 | 6.8026 | 0.483 | 2.9946 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_gated | 60 | 6.5637 | 6.1668 | 0.400 | 3.5366 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_ridge | 60 | 5.6854 | 5.2784 | 0.217 | 4.5710 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_gated | 60 | 4.1362 | 3.7838 | 0.133 | 6.2852 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_ridge | 60 | 3.7324 | 3.3065 | 0.083 | 7.3152 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_gated | 60 | 3.5012 | 3.0876 | 0.050 | 7.4419 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_ridge | 60 | 3.4916 | 2.9993 | 0.067 | 7.9912 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_gated | 60 | 2.6819 | 2.2465 | 0.000 | 8.4033 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_ridge | 60 | 3.0845 | 2.5774 | 0.017 | 8.9066 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_gated | 180 | 7.6596 | 7.2861 | 0.606 | 2.4318 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_ridge | 180 | 6.0950 | 5.7180 | 0.311 | 4.0808 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_gated | 180 | 5.0195 | 4.6639 | 0.183 | 5.3327 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_ridge | 180 | 4.5513 | 4.2212 | 0.122 | 6.2407 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_gated | 180 | 3.9297 | 3.5652 | 0.089 | 6.6243 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_ridge | 180 | 3.8747 | 3.4875 | 0.033 | 7.0319 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_gated | 180 | 3.0234 | 2.6909 | 0.022 | 8.1370 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_ridge | 180 | 3.3232 | 2.8756 | 0.033 | 8.3594 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_gated | 180 | 2.6173 | 2.2063 | 0.006 | 8.4854 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_ridge | 180 | 3.0263 | 2.4903 | 0.017 | 8.7245 | ok |

## Interpretation Stub

Use this run to decide whether the held-out regime-switch failure is repaired by a small number of mechanism labels or whether explicit family coverage remains necessary.
