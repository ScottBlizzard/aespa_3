# EpiCF External Counterfactual Scenario Report

Run ID: `epicf_external_4090_20260701_seed1_server`
Rows: `1782`

Scope: EpiCF provides calibrated ABM factual/counterfactual policy-scenario trajectories. This is an external paired scenario test, not a same-history point-intervention test.

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| oracle_scm | 297 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 297 | 0.4656 | 0.4537 | 0.2590 | 0.118 | -0.0119 |
| pooled_transformer_direct | 297 | 0.4308 | 0.8465 | 0.7397 | 0.296 | 0.4157 |
| pooled_transformer_probe_gated | 297 | 0.4308 | 0.5513 | 0.3357 | 0.189 | 0.1205 |
| pooled_transformer_probe_ridge | 297 | 0.4308 | 0.5007 | 0.2441 | 0.128 | 0.0699 |
| ridge_var_lag21 | 297 | 0.7040 | 1.8128 | 1.5268 | 0.798 | 1.1088 |

## By Anchor And Model

| Anchor | Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |
|---:|---|---:|---:|---:|---:|---:|
| 42 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 42 | persistence | 33 | 0.4276 | 0.4229 | 0.1970 | 0.030 |
| 42 | pooled_transformer_direct | 33 | 0.4178 | 0.8495 | 0.8513 | 0.212 |
| 42 | pooled_transformer_probe_gated | 33 | 0.4178 | 0.4565 | 0.2290 | 0.061 |
| 42 | pooled_transformer_probe_ridge | 33 | 0.4178 | 0.4561 | 0.2013 | 0.091 |
| 42 | ridge_var_lag21 | 33 | 0.5652 | 1.5414 | 1.5697 | 0.879 |
| 55 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 55 | persistence | 33 | 0.4243 | 0.5366 | 0.2485 | 0.152 |
| 55 | pooled_transformer_direct | 33 | 0.4127 | 0.9619 | 0.7574 | 0.212 |
| 55 | pooled_transformer_probe_gated | 33 | 0.4127 | 0.5813 | 0.3542 | 0.242 |
| 55 | pooled_transformer_probe_ridge | 33 | 0.4127 | 0.5167 | 0.2633 | 0.121 |
| 55 | ridge_var_lag21 | 33 | 0.4307 | 1.6864 | 1.4264 | 0.848 |
| 62 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 62 | persistence | 33 | 0.4304 | 0.4617 | 0.2317 | 0.121 |
| 62 | pooled_transformer_direct | 33 | 0.4267 | 0.8693 | 0.6299 | 0.242 |
| 62 | pooled_transformer_probe_gated | 33 | 0.4267 | 0.5637 | 0.3805 | 0.182 |
| 62 | pooled_transformer_probe_ridge | 33 | 0.4267 | 0.5112 | 0.2564 | 0.121 |
| 62 | ridge_var_lag21 | 33 | 0.6419 | 1.8340 | 1.4675 | 0.818 |
| 69 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 69 | persistence | 33 | 0.4418 | 0.4430 | 0.2609 | 0.091 |
| 69 | pooled_transformer_direct | 33 | 0.4235 | 0.8341 | 0.7483 | 0.212 |
| 69 | pooled_transformer_probe_gated | 33 | 0.4235 | 0.4474 | 0.3024 | 0.152 |
| 69 | pooled_transformer_probe_ridge | 33 | 0.4235 | 0.4250 | 0.2192 | 0.091 |
| 69 | ridge_var_lag21 | 33 | 0.6875 | 1.7674 | 1.4772 | 0.818 |
| 76 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 76 | persistence | 33 | 0.4221 | 0.4038 | 0.2508 | 0.152 |
| 76 | pooled_transformer_direct | 33 | 0.4203 | 0.8309 | 0.7913 | 0.273 |
| 76 | pooled_transformer_probe_gated | 33 | 0.4203 | 0.4693 | 0.2934 | 0.152 |
| 76 | pooled_transformer_probe_ridge | 33 | 0.4203 | 0.4802 | 0.2933 | 0.182 |
| 76 | ridge_var_lag21 | 33 | 0.5999 | 1.7077 | 1.4575 | 0.879 |
| 90 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 90 | persistence | 33 | 0.4673 | 0.4232 | 0.2833 | 0.212 |
| 90 | pooled_transformer_direct | 33 | 0.4150 | 0.9050 | 0.7823 | 0.303 |
| 90 | pooled_transformer_probe_gated | 33 | 0.4150 | 0.5364 | 0.2804 | 0.121 |
| 90 | pooled_transformer_probe_ridge | 33 | 0.4150 | 0.5219 | 0.2307 | 0.121 |
| 90 | ridge_var_lag21 | 33 | 0.4775 | 1.7562 | 1.5464 | 0.818 |
| 104 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 104 | persistence | 33 | 0.6438 | 0.5310 | 0.2801 | 0.061 |
| 104 | pooled_transformer_direct | 33 | 0.4732 | 0.9151 | 0.7582 | 0.364 |
| 104 | pooled_transformer_probe_gated | 33 | 0.4732 | 0.6544 | 0.3413 | 0.182 |
| 104 | pooled_transformer_probe_ridge | 33 | 0.4732 | 0.5748 | 0.2459 | 0.152 |
| 104 | ridge_var_lag21 | 33 | 0.7389 | 2.0642 | 1.7168 | 0.727 |
| 118 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 118 | persistence | 33 | 0.4602 | 0.3883 | 0.3047 | 0.091 |
| 118 | pooled_transformer_direct | 33 | 0.3968 | 0.7562 | 0.7262 | 0.424 |
| 118 | pooled_transformer_probe_gated | 33 | 0.3968 | 0.5289 | 0.3845 | 0.303 |
| 118 | pooled_transformer_probe_ridge | 33 | 0.3968 | 0.4779 | 0.2612 | 0.152 |
| 118 | ridge_var_lag21 | 33 | 1.0283 | 2.0203 | 1.6205 | 0.697 |
| 132 | oracle_scm | 33 | 0.0000 | 0.0000 | 0.0000 | 0.000 |
| 132 | persistence | 33 | 0.4726 | 0.4725 | 0.2745 | 0.152 |
| 132 | pooled_transformer_direct | 33 | 0.4911 | 0.6961 | 0.6122 | 0.424 |
| 132 | pooled_transformer_probe_gated | 33 | 0.4911 | 0.7240 | 0.4557 | 0.303 |
| 132 | pooled_transformer_probe_ridge | 33 | 0.4911 | 0.5430 | 0.2255 | 0.121 |
| 132 | ridge_var_lag21 | 33 | 1.1659 | 1.9372 | 1.4589 | 0.697 |
