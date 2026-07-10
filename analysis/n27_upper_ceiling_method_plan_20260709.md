# N27 Upper-Ceiling Method Upgrade Plan

Date: 2026-07-09

## Decision

Do not let the paper become a benchmark-only paper. The benchmark should be the
instrument; the paper identity should be a method problem:

```text
Budgeted intervention-claim discovery for time-series forecasting interfaces.
```

## New Contribution Stack

1. Problem definition:

```text
Given a forecasting interface and a limited intervention-label budget B, select
probes that discover as many unsupported intervention claims as possible.
```

2. Method:

```text
ACST becomes a computable surrogate for unsupported-claim discovery, not a
hand-written score.
```

3. Empirical law:

```text
The best probes for exposing false do-claims are not necessarily the best probes
for repairing those claims. Exposure and repair are different active-learning
objectives.
```

4. Evidence infrastructure:

```text
FI-Bench and EpiCF are evidence scaffolds, not the paper identity.
```

## Immediate Experiment

Implement and run a principled acquisition suite:

```text
random: random query baseline.
forecast_error: bad-forecast baseline.
effect_claim: selects large predicted do-effects.
acst: original ratio score.
acst_product: normalized predicted effect times forecast confidence.
claim_margin: predicted effect minus normalized forecast error.
bicd: budgeted intervention-claim discovery surrogate.
bicd_diverse: BICD plus greedy coverage in representation space.
bicd_adaptive: active sequential BICD; after warmup labels, fit a false-claim classifier and continue selecting.
oracle_false: upper bound using true false-claim labels, for headroom only.
```

## What Would Raise The Paper's Ceiling

Strong positive outcome:

```text
BICD/BICD-diverse approaches oracle_false on exposure while preserving or
improving repair over ACST-frontier. This supports a real method contribution.
```

Strong counterintuitive outcome:

```text
Oracle/exposure-optimal selectors are worse for repair than calibrated/diverse
selectors. This proves that false-claim discovery and repair are distinct
objectives; the paper's novelty becomes the objective separation.
```

Weak outcome:

```text
All principled variants collapse to the old ACST curve. Then novelty remains
mostly in framing and we need a hard external intervention case to lift the
ceiling.
```

## External Evidence Gate

Only add an external dataset if it satisfies at least one condition:

```text
paired factual/counterfactual outcomes;
randomized or quasi-experimental intervention with defensible controls;
accepted simulator with intervention semantics stronger than ordinary
observational forecasting labels.
```

Do not add weak observational proxies. They would lower claim quality.

## Paper Rewrite Trigger

If the N27 experiment gives a strong signal, rewrite:

```text
Title/abstract: from audit benchmark to budgeted intervention-claim discovery.
Method: introduce the objective before FI-Bench.
Experiments: lead with exposure/repair objective separation, then model zoo.
Figures: add a method figure showing discovery objective, surrogate selectors,
and the exposure-vs-repair Pareto surface.
```
