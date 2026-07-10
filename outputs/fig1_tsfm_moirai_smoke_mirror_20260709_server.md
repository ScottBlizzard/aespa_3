# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_tsfm_moirai_smoke_mirror_20260709_server`
Rows: `15`
High-F/low-I examples: `0`
High-F/high-effect-error examples: `0`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| moirai_1.0_R_small_multivariate | 5 | 1.0150 | 2.2916 | 1.7632 | 0.200 | 1.2766 |
| oracle_scm | 5 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| ridge_var_lag12 | 5 | 0.5479 | 2.0264 | 1.7433 | 0.600 | 1.4785 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | moirai_1.0_R_small_multivariate | 1 | 0.6706 | 0.5733 | 0.000 |
| common_driver | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| common_driver | ridge_var_lag12 | 1 | 0.7047 | 0.7104 | 0.000 |
| delayed_effect | moirai_1.0_R_small_multivariate | 1 | 0.1810 | 0.3813 | 0.000 |
| delayed_effect | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | ridge_var_lag12 | 1 | 0.0762 | 0.4264 | 1.000 |
| proxy_variable | moirai_1.0_R_small_multivariate | 1 | 1.5064 | 1.5955 | 0.000 |
| proxy_variable | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | ridge_var_lag12 | 1 | 0.7882 | 1.5890 | 1.000 |
| regime_switch | moirai_1.0_R_small_multivariate | 1 | 1.3976 | 7.7923 | 1.000 |
| regime_switch | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | ridge_var_lag12 | 1 | 1.1247 | 7.2842 | 1.000 |
| seasonal_confounding | moirai_1.0_R_small_multivariate | 1 | 1.3195 | 1.1158 | 0.000 |
| seasonal_confounding | oracle_scm | 1 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 1 | 0.0459 | 0.1222 | 0.000 |
