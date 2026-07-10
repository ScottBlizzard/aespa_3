# N27 External Intervention Case Scan

Date: 2026-07-09

## Purpose

Raise the paper ceiling without weakening claim quality. External evidence must
not become weak observational decoration.

## Hard Gate

An external case is useful only if it has at least one of:

```text
paired factual/counterfactual trajectories;
randomized or quasi-experimental intervention with defensible controls;
accepted simulator with intervention semantics stronger than ordinary
observational forecast labels.
```

## Candidate Classes

### EpiCF-Bench

Status:

```text
Already integrated locally.
Strongest available external paired-scenario case.
Grounded in calibrated agent-based epidemic simulation with factual and
counterfactual policy trajectories.
```

Use:

```text
Keep as the current external counterfactual-scenario evidence.
Do not overclaim real same-history do validation.
```

Source:

```text
https://arxiv.org/abs/2606.05692
```

### California Proposition 99 / Synthetic Control

Status:

```text
Real policy panel with a classic quasi-experimental counterfactual design.
Useful for realism and reader familiarity.
Not a paired ground-truth do-future; synthetic-control counterfactual is an
estimator, not observed truth.
```

Possible use:

```text
Add as a real-policy audit case only if framed as quasi-experimental sanity,
not as ground-truth intervention validation.
```

Sources:

```text
https://www.nber.org/system/files/working_papers/w12831/revisions/w12831.rev0.pdf
https://synth-inference.github.io/synthdid/reference/california_prop99.html
```

### Generic CausalImpact / Interrupted Time Series Examples

Status:

```text
Useful for motivation but usually lack ground-truth counterfactual labels.
They risk lowering evidence quality if treated as validation.
```

Use:

```text
Do not add as a main experiment unless the dataset has transparent controls and
the paper explicitly marks it as estimated counterfactual evidence.
```

## Decision

For upper-ceiling work, prioritize N27 method upgrade first:

```text
If BICD creates a stronger exposure/repair separation, rewrite the paper as a
method paper.
If BICD is weak, then add a real-policy quasi-experiment such as Proposition 99
as a scoped external sanity check, not as a main causal validity proof.
```
