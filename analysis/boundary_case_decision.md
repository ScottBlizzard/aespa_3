# Semi-Real / Boundary Case Decision

> Last updated: 2026-07-01

## Decision

Do not add a paper-facing semi-real causal claim in the current draft unless a
dataset with defensible intervention semantics is selected and documented.

## Reason

The current evidence is strong for controlled stress testing because FI-Bench
provides paired observational and do-intervention futures from known structural
mechanisms. A semi-real time-series dataset would likely lack ground-truth
counterfactual futures, so it could show relevance but not validate
intervention-effect or do-trajectory correctness.

## Allowed Use If Added Later

A semi-real case may be added only as a boundary or relevance study:

```text
allowed: show that ACST selects plausible high-risk intervention queries
allowed: show that graph/forecast/effect axes disagree qualitatively
not allowed: claim true real-world causal effects without intervention labels
not allowed: use semi-real results to replace FI-Bench ground truth
```

## Draft Limitation Text

The empirical evidence in this paper is intentionally centered on synthetic
paired interventions, because counterfactual futures are required to evaluate
intervention-effect and do-trajectory fidelity. Semi-real time-series datasets
can demonstrate relevance, but without observed intervention outcomes they
cannot determine whether a predicted do-effect is correct. We therefore treat
real-world deployment validity as outside the scope of the present evidence and
focus on controlled stress tests where the ground truth is known.

