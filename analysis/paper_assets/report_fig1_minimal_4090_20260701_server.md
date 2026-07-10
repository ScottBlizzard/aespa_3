# Figure 1 Minimal Forecast-Intervention Gap Report

Run ID: `fig1_minimal_4090_20260701_server`
Rows: `1000`
High-F/low-I examples: `57`
High-F/high-effect-error examples: `183`

## By Model

| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |
|---|---:|---:|---:|---:|---:|---:|
| mlp_lag12 | 200 | 0.6415 | 2.4267 | 1.9896 | 0.450 | 1.7852 |
| oracle_scm | 200 | 0.0000 | 0.0000 | 0.0000 | 0.000 | 0.0000 |
| persistence | 200 | 1.2159 | 3.0060 | 1.9549 | 0.200 | 1.7901 |
| ridge_var_lag12 | 200 | 0.6011 | 2.4206 | 2.0078 | 0.655 | 1.8195 |
| ridge_var_lag4 | 200 | 0.5835 | 2.3505 | 1.9293 | 0.525 | 1.7670 |

## By Trap And Model

| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |
|---|---|---:|---:|---:|---:|
| common_driver | mlp_lag12 | 40 | 1.0367 | 1.0866 | 0.575 |
| common_driver | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| common_driver | persistence | 40 | 1.0698 | 1.0698 | 0.000 |
| common_driver | ridge_var_lag12 | 40 | 0.9520 | 1.0103 | 0.475 |
| common_driver | ridge_var_lag4 | 40 | 0.8904 | 0.8952 | 0.275 |
| delayed_effect | mlp_lag12 | 40 | 0.2011 | 0.3870 | 0.175 |
| delayed_effect | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| delayed_effect | persistence | 40 | 1.6319 | 1.8369 | 0.000 |
| delayed_effect | ridge_var_lag12 | 40 | 0.1703 | 0.6673 | 1.000 |
| delayed_effect | ridge_var_lag4 | 40 | 0.1828 | 0.4656 | 0.975 |
| proxy_variable | mlp_lag12 | 40 | 0.9308 | 0.9214 | 0.500 |
| proxy_variable | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| proxy_variable | persistence | 40 | 1.0744 | 1.0744 | 0.000 |
| proxy_variable | ridge_var_lag12 | 40 | 0.9269 | 1.0741 | 0.800 |
| proxy_variable | ridge_var_lag4 | 40 | 0.8991 | 0.9217 | 0.375 |
| regime_switch | mlp_lag12 | 40 | 0.9455 | 9.4391 | 1.000 |
| regime_switch | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| regime_switch | persistence | 40 | 1.1331 | 9.8785 | 1.000 |
| regime_switch | ridge_var_lag12 | 40 | 0.8949 | 9.2330 | 1.000 |
| regime_switch | ridge_var_lag4 | 40 | 0.8686 | 9.2632 | 1.000 |
| seasonal_confounding | mlp_lag12 | 40 | 0.0933 | 0.2996 | 0.000 |
| seasonal_confounding | oracle_scm | 40 | 0.0000 | 0.0000 | 0.000 |
| seasonal_confounding | persistence | 40 | 1.1704 | 1.1704 | 0.000 |
| seasonal_confounding | ridge_var_lag12 | 40 | 0.0612 | 0.1182 | 0.000 |
| seasonal_confounding | ridge_var_lag4 | 40 | 0.0767 | 0.2067 | 0.000 |
