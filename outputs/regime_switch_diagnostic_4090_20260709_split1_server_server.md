# Regime-Switch Repair Diagnostic: regime_switch_diagnostic_4090_20260709_split1_server

## Configuration

- budgets: [0, 5, 10, 20, 40, 80]
- selection strategies: ['random', 'acst', 'effect']
- random repeats: 3
- test seeds: [220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279]
- final LOTO next-step MSE: 0.083896
- final in-family next-step MSE: 0.140625

## Summary

| Condition | Selection | Budget | Model | N | DoErr | EffectErr | False | PredEffect | FailureMode |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| in_family_full | full_family | 160 | pooled_transformer_direct | 60 | 9.0969 | 8.7310 | 0.967 | 0.9968 | magnitude_failure |
| in_family_full | full_family | 160 | pooled_transformer_probe_gated | 60 | 1.9707 | 1.5030 | 0.000 | 9.5225 | ok |
| in_family_full | full_family | 160 | pooled_transformer_probe_ridge | 60 | 2.3742 | 1.8505 | 0.000 | 9.4540 | ok |
| loto_no_regime_labels | none | 0 | oracle_scm | 60 | 0.0000 | 0.0000 | 0.000 | 9.7278 | ok |
| loto_no_regime_labels | none | 0 | pooled_transformer_direct | 60 | 9.9010 | 9.7553 | 1.000 | -0.0275 | missed_large_effect |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_gated | 60 | 9.8542 | 9.7278 | 1.000 | 0.0000 | missed_large_effect |
| loto_no_regime_labels | none | 0 | pooled_transformer_probe_ridge | 60 | 9.8580 | 9.7316 | 1.000 | -0.0038 | missed_large_effect |
| loto_no_regime_labels | none | 0 | ridge_var_lag12 | 60 | 9.4075 | 9.1392 | 1.000 | 0.5886 | magnitude_failure |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_gated | 60 | 5.7178 | 5.4865 | 0.283 | 4.2740 | ok |
| loto_plus_regime_labels | acst | 5 | pooled_transformer_probe_ridge | 60 | 4.7729 | 4.4502 | 0.167 | 5.3946 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_gated | 60 | 4.2700 | 3.9521 | 0.100 | 6.0556 | ok |
| loto_plus_regime_labels | acst | 10 | pooled_transformer_probe_ridge | 60 | 3.8653 | 3.4129 | 0.033 | 6.6395 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_gated | 60 | 2.6981 | 2.2757 | 0.000 | 8.0378 | ok |
| loto_plus_regime_labels | acst | 20 | pooled_transformer_probe_ridge | 60 | 3.0174 | 2.5850 | 0.000 | 8.7904 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_gated | 60 | 2.4041 | 1.8251 | 0.017 | 9.1184 | ok |
| loto_plus_regime_labels | acst | 40 | pooled_transformer_probe_ridge | 60 | 2.9053 | 2.2157 | 0.033 | 9.4503 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_gated | 60 | 2.3454 | 1.8047 | 0.033 | 9.1072 | ok |
| loto_plus_regime_labels | acst | 80 | pooled_transformer_probe_ridge | 60 | 2.6155 | 1.9786 | 0.033 | 9.3868 | ok |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_gated | 60 | 5.4903 | 5.2450 | 0.317 | 4.5290 | ok |
| loto_plus_regime_labels | effect | 5 | pooled_transformer_probe_ridge | 60 | 4.4649 | 4.1659 | 0.133 | 5.8425 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_gated | 60 | 3.8742 | 3.5887 | 0.100 | 6.4824 | ok |
| loto_plus_regime_labels | effect | 10 | pooled_transformer_probe_ridge | 60 | 3.4157 | 3.1090 | 0.033 | 7.4725 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_gated | 60 | 2.7076 | 2.3242 | 0.000 | 8.1064 | ok |
| loto_plus_regime_labels | effect | 20 | pooled_transformer_probe_ridge | 60 | 3.1943 | 2.7826 | 0.017 | 8.5120 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_gated | 60 | 2.3774 | 1.7813 | 0.033 | 9.0545 | ok |
| loto_plus_regime_labels | effect | 40 | pooled_transformer_probe_ridge | 60 | 3.0431 | 2.5131 | 0.000 | 9.1997 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_gated | 60 | 2.3068 | 1.7436 | 0.033 | 9.2279 | ok |
| loto_plus_regime_labels | effect | 80 | pooled_transformer_probe_ridge | 60 | 2.6206 | 1.9303 | 0.033 | 9.3642 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_gated | 180 | 6.7911 | 6.6287 | 0.506 | 3.2402 | ok |
| loto_plus_regime_labels | random | 5 | pooled_transformer_probe_ridge | 180 | 5.7101 | 5.5257 | 0.267 | 4.4038 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_gated | 180 | 4.1327 | 3.7915 | 0.106 | 6.2396 | ok |
| loto_plus_regime_labels | random | 10 | pooled_transformer_probe_ridge | 180 | 3.8172 | 3.3812 | 0.050 | 6.8568 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_gated | 180 | 3.4694 | 3.0504 | 0.083 | 7.2938 | ok |
| loto_plus_regime_labels | random | 20 | pooled_transformer_probe_ridge | 180 | 3.2755 | 2.8174 | 0.039 | 8.0512 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_gated | 180 | 2.6685 | 2.2130 | 0.039 | 8.7015 | ok |
| loto_plus_regime_labels | random | 40 | pooled_transformer_probe_ridge | 180 | 3.0555 | 2.5332 | 0.044 | 8.9104 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_gated | 180 | 2.4616 | 1.9383 | 0.028 | 9.3479 | ok |
| loto_plus_regime_labels | random | 80 | pooled_transformer_probe_ridge | 180 | 2.7892 | 2.1264 | 0.028 | 9.5513 | ok |

## Interpretation Stub

Use this run to decide whether the held-out regime-switch failure is repaired by a small number of mechanism labels or whether explicit family coverage remains necessary.
