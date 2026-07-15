# EpiCF Feature Availability Contract

Date: 2026-07-13  
Scope: N43/N45 acquisition and correction features derived from EpiCF-Bench.  
Purpose: distinguish file visibility from query-time and deployment-time availability.

## Source Boundary

The EpiCF paper formulates counterfactual prediction from static covariates,
dynamic covariates, an observed outcome trajectory, and an alternative policy
sequence. The official repository preprocesses the raw ABM table into separate
`y`, `a`, and `x` files. Its counterfactual `x_test` includes scenario-specific
S/E/R/M compartments, while counterfactual outcomes remain in `y_test`.

Primary sources:

```text
papers/pdfs/epicf_bench_kdd2026.pdf, Section 5.1
https://github.com/complex-ai-lab/epi-cf-benchmark
https://github.com/complex-ai-lab/epi-cf-benchmark/blob/main/src/epicf_benchmark/preprocessing.py
external/epicf/data_dictionary.csv
```

## Column-Level Contract

| Feature family | Local columns | Source | Available time | Cost/status | Contract class |
|---|---|---|---|---|---|
| Factual cases | `0-F` or `F-F` | calibrated ABM factual trajectory | through anchor | benchmark-provided; corresponds to observed outcome history in the official task | factual-history |
| Counterfactual cases | `0-CF`, `CF-F`, `F-CF`, `CF-CF` | calibrated ABM scenario output | full trajectory in file | ground-truth counterfactual outcome; future is the paid audit label | label-revealed |
| Policy sequence | `treatment`, `school_treatment`, `occ_treatment` and pointwise complements | observed policy plus declared alternative | before query | declared action metadata | deployment-visible |
| Population and age | `population_size`, age bands | public demographic data | before query | static public covariates | deployment-visible |
| Mobility | six Google mobility channels | public mobility data | through anchor | observed dynamic covariates | deployment-visible |
| S/E/R/M states | scenario-suffixed susceptible, exposed, recovered, dead | internal ABM state | full trajectory in file | official benchmark `x`; not directly observed in deployment | benchmark-visible |
| Frozen-model predictions | forecasts and encoded representations | deterministic function of an allowed context | before query | computed, no queried outcome | derived-visible |
| Audit label | post-anchor counterfactual effect trajectory | difference between factual and counterfactual outcomes | only after query | consumes one intervention-label query | label-revealed |

No acquisition policy may read post-anchor counterfactual outcomes or any
quantity computed from them before selection. The existing hidden-label tests
cover this requirement, but they do not by themselves establish deployment
availability of pre-anchor scenario variables.

## Frozen Feature Contracts

### `paired_scenario`

Legacy N43/N45 contract. The observational context is factual and the edited
context is the complete counterfactual scenario prefix, including
counterfactual cases and S/E/R/M states. This is a paired-scenario forecasting
protocol. It is benchmark-visible but exceeds the official `y/a/x` prediction
interface because it exposes counterfactual outcome history.

### `official_covariates`

The observational context is factual. The edited context keeps the factual
outcome prefix but uses the alternative policy and scenario-specific
benchmark covariates, including S/E/R/M. This mirrors the official split
between factual `y`, alternative `a`, and counterfactual `x`; it does not claim
that S/E/R/M are directly observable in real deployment.

### `deployment_factual`

The forecaster is trained and evaluated only on:

```text
factual cases
policy channels
population
age bands
mobility channels
```

All S/E/R/M channels are removed. The edited context copies factual history
and changes only the declared policy channels to their alternative sequence.
Counterfactual cases and all scenario-specific states are label-only and never
enter acquisition or correction features.

## Interpretation Rule

- A result under `paired_scenario` supports only a paired-scenario benchmark claim.
- A result under `official_covariates` supports the official EpiCF input contract.
- A result under `deployment_factual` supports the stricter public-covariate interface used in the N50 sensitivity.
- None of the three contracts turns EpiCF into real-world intervention ground truth or an independent second ABM domain.
