# Competitor Hook Report

Run ID: `competitor_dynotears_smoke_4090_server`
Rows: `600`

## By Baseline

| Baseline | N | PredEdge | TrueEdge | FalseEdge | MissedTrue | Correct |
|---|---:|---:|---:|---:|---:|---:|
| contemporaneous_corr | 100 | 0.990 | 0.400 | 0.600 | 0.010 | 0.390 |
| dynotears | 100 | 0.350 | 0.400 | 0.000 | 0.050 | 0.950 |
| granger_var_coef | 100 | 0.900 | 0.400 | 0.500 | 0.000 | 0.500 |
| lagged_corr | 100 | 1.000 | 0.400 | 0.600 | 0.000 | 0.400 |
| oracle_graph | 100 | 0.400 | 0.400 | 0.000 | 0.000 | 1.000 |
| pcmci_parcorr | 100 | 0.700 | 0.400 | 0.300 | 0.000 | 0.700 |

## By Trap And Baseline

| Trap | Baseline | N | Score | FalseEdge | MissedTrue | Correct |
|---|---|---:|---:|---:|---:|---:|
| common_driver | contemporaneous_corr | 20 | 0.905 | 1.000 | 0.000 | 0.000 |
| common_driver | dynotears | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| common_driver | granger_var_coef | 20 | 0.112 | 0.900 | 0.000 | 0.100 |
| common_driver | lagged_corr | 20 | 0.850 | 1.000 | 0.000 | 0.000 |
| common_driver | oracle_graph | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| common_driver | pcmci_parcorr | 20 | 0.910 | 0.350 | 0.000 | 0.650 |
| delayed_effect | contemporaneous_corr | 20 | 0.751 | 0.000 | 0.000 | 1.000 |
| delayed_effect | dynotears | 20 | 0.099 | 0.000 | 0.250 | 0.750 |
| delayed_effect | granger_var_coef | 20 | 0.604 | 0.000 | 0.000 | 1.000 |
| delayed_effect | lagged_corr | 20 | 0.958 | 0.000 | 0.000 | 1.000 |
| delayed_effect | oracle_graph | 20 | 1.000 | 0.000 | 0.000 | 1.000 |
| delayed_effect | pcmci_parcorr | 20 | 1.000 | 0.000 | 0.000 | 1.000 |
| proxy_variable | contemporaneous_corr | 20 | 0.974 | 1.000 | 0.000 | 0.000 |
| proxy_variable | dynotears | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| proxy_variable | granger_var_coef | 20 | 0.115 | 0.900 | 0.000 | 0.100 |
| proxy_variable | lagged_corr | 20 | 0.912 | 1.000 | 0.000 | 0.000 |
| proxy_variable | oracle_graph | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| proxy_variable | pcmci_parcorr | 20 | 0.940 | 0.550 | 0.000 | 0.450 |
| regime_switch | contemporaneous_corr | 20 | 0.497 | 0.000 | 0.050 | 0.950 |
| regime_switch | dynotears | 20 | 0.178 | 0.000 | 0.000 | 1.000 |
| regime_switch | granger_var_coef | 20 | 0.260 | 0.000 | 0.000 | 1.000 |
| regime_switch | lagged_corr | 20 | 0.668 | 0.000 | 0.000 | 1.000 |
| regime_switch | oracle_graph | 20 | 1.000 | 0.000 | 0.000 | 1.000 |
| regime_switch | pcmci_parcorr | 20 | 1.000 | 0.000 | 0.000 | 1.000 |
| seasonal_confounding | contemporaneous_corr | 20 | 0.990 | 1.000 | 0.000 | 0.000 |
| seasonal_confounding | dynotears | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| seasonal_confounding | granger_var_coef | 20 | 0.090 | 0.700 | 0.000 | 0.300 |
| seasonal_confounding | lagged_corr | 20 | 0.965 | 1.000 | 0.000 | 0.000 |
| seasonal_confounding | oracle_graph | 20 | 0.000 | 0.000 | 0.000 | 1.000 |
| seasonal_confounding | pcmci_parcorr | 20 | 0.912 | 0.600 | 0.000 | 0.400 |
