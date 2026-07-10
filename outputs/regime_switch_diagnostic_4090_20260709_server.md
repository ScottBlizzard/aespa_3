# Regime-Switch Repair Diagnostic: regime_switch_diagnostic_4090_20260709_server

## Configuration

- budgets: [0, 5, 10, 20, 40, 80]
- selection strategies: ['random', 'acst', 'effect']
- random repeats: 3
- test seeds: [160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219]
- final LOTO next-step MSE: 0.083760
- final in-family next-step MSE: 0.140368

## Summary

| Condition | Selection | Budget | Model | N | DoErr | EffectErr | False | PredEffect | FailureMode |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| in_family_full | full_family | 160 | pooled_transformer_direct | 60 | 9.4966 | 9.1594 | 1.000 | 0.5374 | magnitude_failure |
| in_family_full | full_family | 160 | pooled_transformer_probe_gated | 60 | 1.7212 | 1.3751 | 0.000 | 9.7862 | ok |
| in_family_full | full_family | 160 | pooled_transformer_probe_ridge | 60 | 1.9374 | 1.4841 | 0.000 | 9.8687 | ok |
| loto_no_regime_labels | none | 0 | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 | 9.6968 | ok |
| loto_no_regime_labels | none | 0 | pooled_transformer_direct | 60 | 9.6633 | 9.4676 | 1.000 | 0.2292 | magnitude_failure |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_gated | 60 | 9.8862 | 9.6968 | 1.000 | 0.0000 | missed_large_effect |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_ridge | 60 | 9.8833 | 9.6942 | 1.000 | 0.0026 | missed_large_effect |
| loto_no_regime_labels | none | 0 | ridge_var_lag12 | 60 | 9.3820 | 9.1047 | 1.000 | 0.5920 | magnitude_failure |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_gated | 60 | 7.8567 | 7.6926 | 0.683 | 2.0801 | missed_large_effect |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_ridge | 60 | 6.5675 | 6.3664 | 0.400 | 3.5151 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_gated | 60 | 7.0920 | 6.9207 | 0.583 | 2.9403 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_ridge | 60 | 6.1015 | 5.8975 | 0.350 | 4.2250 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_gated | 60 | 6.0062 | 5.8177 | 0.383 | 4.0547 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_ridge | 60 | 5.1600 | 4.8773 | 0.200 | 5.2098 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_gated | 60 | 3.9511 | 3.7362 | 0.183 | 6.9321 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_ridge | 60 | 3.5142 | 3.1108 | 0.067 | 8.1055 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_gated | 60 | 2.8169 | 2.5476 | 0.017 | 8.2159 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_ridge | 60 | 3.1963 | 2.8429 | 0.033 | 8.2689 | ok |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_gated | 60 | 8.3658 | 8.1698 | 0.783 | 1.5270 | missed_large_effect |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_ridge | 60 | 7.2030 | 6.9816 | 0.517 | 2.7152 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_gated | 60 | 6.7142 | 6.4256 | 0.517 | 3.4026 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_ridge | 60 | 5.2249 | 4.8284 | 0.200 | 5.2678 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_gated | 60 | 5.8297 | 5.5785 | 0.367 | 4.3123 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_ridge | 60 | 4.8047 | 4.4498 | 0.133 | 5.7083 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_gated | 60 | 3.4650 | 3.1696 | 0.067 | 7.2136 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_ridge | 60 | 3.4348 | 3.0595 | 0.050 | 8.2462 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_gated | 60 | 2.9280 | 2.6894 | 0.017 | 8.0905 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_ridge | 60 | 3.4727 | 3.0914 | 0.050 | 8.1948 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_gated | 180 | 6.5198 | 6.3076 | 0.378 | 3.4274 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_ridge | 180 | 5.3058 | 5.0856 | 0.206 | 5.0646 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_gated | 180 | 6.5347 | 6.3023 | 0.461 | 3.5354 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_ridge | 180 | 5.1438 | 4.8619 | 0.217 | 5.2675 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_gated | 180 | 3.9092 | 3.6701 | 0.100 | 6.7592 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_ridge | 180 | 3.8590 | 3.5320 | 0.078 | 7.3319 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_gated | 180 | 3.3279 | 3.0598 | 0.050 | 7.7367 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_ridge | 180 | 3.6857 | 3.3364 | 0.067 | 8.1354 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_gated | 180 | 2.7641 | 2.5205 | 0.011 | 8.4124 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_ridge | 180 | 3.1748 | 2.7902 | 0.044 | 8.6626 | ok |

## Interpretation Stub

Use this run to decide whether the held-out regime-switch failure is repaired by a small number of mechanism labels or whether explicit family coverage remains necessary.
