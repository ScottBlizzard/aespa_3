# Competitor Hook Report

Run ID: `competitor_pcmci_4090_20260701_server`
Rows: `2500`

## By Baseline

| Baseline | N | PredEdge | TrueEdge | FalseEdge | MissedTrue | Correct |
|---|---:|---:|---:|---:|---:|---:|
| contemporaneous_corr | 500 | 0.994 | 0.400 | 0.600 | 0.006 | 0.394 |
| granger_var_coef | 500 | 0.864 | 0.400 | 0.464 | 0.000 | 0.536 |
| lagged_corr | 500 | 1.000 | 0.400 | 0.600 | 0.000 | 0.400 |
| oracle_graph | 500 | 0.400 | 0.400 | 0.000 | 0.000 | 1.000 |
| pcmci_parcorr | 500 | 0.668 | 0.400 | 0.268 | 0.000 | 0.732 |

## By Trap And Baseline

| Trap | Baseline | N | Score | FalseEdge | MissedTrue | Correct |
|---|---|---:|---:|---:|---:|---:|
| common_driver | contemporaneous_corr | 100 | 0.906 | 1.000 | 0.000 | 0.000 |
| common_driver | granger_var_coef | 100 | 0.108 | 0.850 | 0.000 | 0.150 |
| common_driver | lagged_corr | 100 | 0.850 | 1.000 | 0.000 | 0.000 |
| common_driver | oracle_graph | 100 | 0.000 | 0.000 | 0.000 | 1.000 |
| common_driver | pcmci_parcorr | 100 | 0.910 | 0.390 | 0.000 | 0.610 |
| delayed_effect | contemporaneous_corr | 100 | 0.753 | 0.000 | 0.000 | 1.000 |
| delayed_effect | granger_var_coef | 100 | 0.625 | 0.000 | 0.000 | 1.000 |
| delayed_effect | lagged_corr | 100 | 0.958 | 0.000 | 0.000 | 1.000 |
| delayed_effect | oracle_graph | 100 | 1.000 | 0.000 | 0.000 | 1.000 |
| delayed_effect | pcmci_parcorr | 100 | 1.000 | 0.000 | 0.000 | 1.000 |
| proxy_variable | contemporaneous_corr | 100 | 0.971 | 1.000 | 0.000 | 0.000 |
| proxy_variable | granger_var_coef | 100 | 0.111 | 0.830 | 0.000 | 0.170 |
| proxy_variable | lagged_corr | 100 | 0.905 | 1.000 | 0.000 | 0.000 |
| proxy_variable | oracle_graph | 100 | 0.000 | 0.000 | 0.000 | 1.000 |
| proxy_variable | pcmci_parcorr | 100 | 0.922 | 0.450 | 0.000 | 0.550 |
| regime_switch | contemporaneous_corr | 100 | 0.491 | 0.000 | 0.030 | 0.970 |
| regime_switch | granger_var_coef | 100 | 0.258 | 0.000 | 0.000 | 1.000 |
| regime_switch | lagged_corr | 100 | 0.672 | 0.000 | 0.000 | 1.000 |
| regime_switch | oracle_graph | 100 | 1.000 | 0.000 | 0.000 | 1.000 |
| regime_switch | pcmci_parcorr | 100 | 1.000 | 0.000 | 0.000 | 1.000 |
| seasonal_confounding | contemporaneous_corr | 100 | 0.990 | 1.000 | 0.000 | 0.000 |
| seasonal_confounding | granger_var_coef | 100 | 0.093 | 0.640 | 0.000 | 0.360 |
| seasonal_confounding | lagged_corr | 100 | 0.965 | 1.000 | 0.000 | 0.000 |
| seasonal_confounding | oracle_graph | 100 | 0.000 | 0.000 | 0.000 | 1.000 |
| seasonal_confounding | pcmci_parcorr | 100 | 0.924 | 0.500 | 0.000 | 0.500 |
