# EpiCF External Counterfactual Scenario Report

Run ID: `epicf_external_4090_20260701_server`
Rows: `1782`

Scope: EpiCF provides calibrated ABM factual/counterfactual policy-scenario trajectories. This is an external paired scenario test, not a same-history point-intervention test.

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 297 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 297 | 0.4806 | 0.5010 | 0.3408 | 0.209 | 0.0204 |
| pooled_transformer_direct | 297 | 0.4543 | 0.8153 | 0.7279 | 0.320 | 0.3610 |
| pooled_transformer_probe_gated | 297 | 0.4543 | 0.5006 | 0.2993 | 0.158 | 0.0463 |
| pooled_transformer_probe_ridge | 297 | 0.4543 | 0.5061 | 0.2667 | 0.121 | 0.0518 |
| ridge_var_lag21 | 297 | 0.7552 | 1.7474 | 1.3853 | 0.761 | 0.9923 |

## By Anchor And Model

| Anchor | Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|---:|
| 42 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 42 | persistence | 33 | 0.4910 | 0.4871 | 0.2878 | 0.152 |
| 42 | pooled_transformer_direct | 33 | 0.4533 | 0.9755 | 0.8074 | 0.364 |
| 42 | pooled_transformer_probe_gated | 33 | 0.4533 | 0.5490 | 0.2779 | 0.091 |
| 42 | pooled_transformer_probe_ridge | 33 | 0.4533 | 0.5411 | 0.2839 | 0.121 |
| 42 | ridge_var_lag21 | 33 | 0.5462 | 1.5033 | 1.2245 | 0.818 |
| 55 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 55 | persistence | 33 | 0.4679 | 0.6111 | 0.3994 | 0.333 |
| 55 | pooled_transformer_direct | 33 | 0.5048 | 0.7228 | 0.6559 | 0.364 |
| 55 | pooled_transformer_probe_gated | 33 | 0.5048 | 0.5441 | 0.3566 | 0.273 |
| 55 | pooled_transformer_probe_ridge | 33 | 0.5048 | 0.5071 | 0.3121 | 0.212 |
| 55 | ridge_var_lag21 | 33 | 0.4783 | 1.4205 | 1.1492 | 0.727 |
| 62 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 62 | persistence | 33 | 0.4103 | 0.5600 | 0.3701 | 0.212 |
| 62 | pooled_transformer_direct | 33 | 0.4052 | 0.8349 | 0.7940 | 0.455 |
| 62 | pooled_transformer_probe_gated | 33 | 0.4052 | 0.4209 | 0.2420 | 0.182 |
| 62 | pooled_transformer_probe_ridge | 33 | 0.4052 | 0.4983 | 0.3110 | 0.212 |
| 62 | ridge_var_lag21 | 33 | 0.6787 | 1.7443 | 1.3752 | 0.758 |
| 69 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 69 | persistence | 33 | 0.4020 | 0.5256 | 0.3856 | 0.212 |
| 69 | pooled_transformer_direct | 33 | 0.4088 | 0.8045 | 0.7746 | 0.303 |
| 69 | pooled_transformer_probe_gated | 33 | 0.4088 | 0.4375 | 0.2512 | 0.121 |
| 69 | pooled_transformer_probe_ridge | 33 | 0.4088 | 0.4586 | 0.2948 | 0.091 |
| 69 | ridge_var_lag21 | 33 | 0.7090 | 1.7594 | 1.4238 | 0.758 |
| 76 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 76 | persistence | 33 | 0.4429 | 0.5440 | 0.3517 | 0.182 |
| 76 | pooled_transformer_direct | 33 | 0.3694 | 0.7425 | 0.7338 | 0.273 |
| 76 | pooled_transformer_probe_gated | 33 | 0.3694 | 0.4589 | 0.2428 | 0.061 |
| 76 | pooled_transformer_probe_ridge | 33 | 0.3694 | 0.4807 | 0.2637 | 0.061 |
| 76 | ridge_var_lag21 | 33 | 0.6229 | 1.8950 | 1.5654 | 0.909 |
| 90 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 90 | persistence | 33 | 0.4969 | 0.4875 | 0.3029 | 0.242 |
| 90 | pooled_transformer_direct | 33 | 0.4120 | 0.8127 | 0.7050 | 0.152 |
| 90 | pooled_transformer_probe_gated | 33 | 0.4120 | 0.4625 | 0.2761 | 0.121 |
| 90 | pooled_transformer_probe_ridge | 33 | 0.4120 | 0.4575 | 0.2031 | 0.091 |
| 90 | ridge_var_lag21 | 33 | 0.5770 | 1.6925 | 1.4224 | 0.818 |
| 104 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 104 | persistence | 33 | 0.6114 | 0.5349 | 0.3117 | 0.182 |
| 104 | pooled_transformer_direct | 33 | 0.4705 | 0.8856 | 0.7294 | 0.273 |
| 104 | pooled_transformer_probe_gated | 33 | 0.4705 | 0.5347 | 0.2599 | 0.152 |
| 104 | pooled_transformer_probe_ridge | 33 | 0.4705 | 0.5568 | 0.2377 | 0.061 |
| 104 | ridge_var_lag21 | 33 | 0.8952 | 2.0629 | 1.6102 | 0.818 |
| 118 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 118 | persistence | 33 | 0.5620 | 0.3914 | 0.3711 | 0.212 |
| 118 | pooled_transformer_direct | 33 | 0.5536 | 0.8167 | 0.7390 | 0.485 |
| 118 | pooled_transformer_probe_gated | 33 | 0.5536 | 0.5511 | 0.4153 | 0.212 |
| 118 | pooled_transformer_probe_ridge | 33 | 0.5536 | 0.5625 | 0.2609 | 0.182 |
| 118 | ridge_var_lag21 | 33 | 1.1580 | 1.8293 | 1.4039 | 0.636 |
| 132 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 132 | persistence | 33 | 0.4409 | 0.3674 | 0.2872 | 0.152 |
| 132 | pooled_transformer_direct | 33 | 0.5113 | 0.7425 | 0.6117 | 0.212 |
| 132 | pooled_transformer_probe_gated | 33 | 0.5113 | 0.5465 | 0.3716 | 0.212 |
| 132 | pooled_transformer_probe_ridge | 33 | 0.5113 | 0.4928 | 0.2328 | 0.061 |
| 132 | ridge_var_lag21 | 33 | 1.1311 | 1.8199 | 1.2929 | 0.606 |
