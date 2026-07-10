# Experiment Fix Plan

> Last updated: 2026-07-01  
> Purpose: avoid ad hoc rescue loops. Every failure should either sharpen the claim, trigger a scoped redesign, or stop a route.

---

## F1. Figure 1 Does Not Show a Gap

Symptom:

```text
ForecastError and InterventionError are strongly correlated, or all models
that forecast well also predict interventions well.
```

Likely causes:

```text
trap mechanisms are too easy
interventions are too close to observational support
forecaster is accidentally using oracle SCM information
metric normalization hides the gap
```

Fix order:

1. Inspect each trap family separately.
2. Increase causal ambiguity: common driver strength, proxy correlation, delayed horizon, regime switch sharpness.
3. Separate short-horizon forecasting from long-horizon intervention effects.
4. Add a negative control with oracle SCM to verify InterventionError can be low.
5. If still weak, stop the current thesis.

Do not:

```text
add TSFMs, active learning, or more baselines before the phenomenon exists.
```

---

## F2. Gap Exists Only for Weak Models

Symptom:

```text
persistence/VAR fail interventions, but stronger neural forecasters solve them.
```

Fix order:

1. Treat this as useful boundary evidence.
2. Add harder traps where forecast features remain predictive but intervention target changes.
3. Evaluate whether the paper becomes "strong forecasters learn intervention proxies" and decide if the claim weakens too much.

Stop condition:

```text
If TSFMs and strong neural forecasters consistently have low intervention error,
the paper should pivot away from stress testing.
```

---

## F3. TSFM Integration Is Slow or Unstable

Symptom:

```text
Chronos/TimesFM/Moirai/MOMENT wrappers consume too much time before Figure 1 is validated.
```

Fix order:

1. Finish FI-Bench and local Figure 1 using simple forecasters.
2. Add Chronos only.
3. Use one representative open TSFM for P0.
4. Defer other TSFMs to appendix or future work.

Do not:

```text
let package integration decide the paper identity.
```

---

## F4. CausalTimePrior Overlap Looks Too Strong

Symptom:

```text
Reviewers can say the benchmark/generator already exists.
```

Fix:

```text
Reframe FI-Bench as a stress-test suite organized around forecast-intervention
separability, not as a general interventional time-series prior.
```

Required experiment:

```text
Show traps where forecasting leaderboard order differs from intervention
leaderboard order.
```

---

## F5. Active Probing Does Not Beat Random

Symptom:

```text
ACST budget curve is tied with or worse than random/uncertainty.
```

Fix order:

1. Check whether the causal probe uncertainty is calibrated.
2. Separate "expose false claims" from "repair false claims"; the first may be easier.
3. Use oracle trap labels only as analysis, not as acquisition input.
4. If no improvement, drop ACST to analysis and make the paper a stress-test/evaluation paper.

Allowed pivot:

```text
Forecast-intervention gap benchmark + audit protocol, without claiming active probing superiority.
```

---

## F6. Semi-Real Case Study Is Messy

Symptom:

```text
traffic/electricity/air-quality case study lacks credible ground truth.
```

Fix:

```text
Use semi-synthetic interventions and state the boundary explicitly.
```

Do not claim:

```text
real causal effects are known
real deployment is certified
```

---

## F7. Server Runs Diverge From Local Smoke

Symptom:

```text
server multi-seed result does not reproduce the local phenomenon.
```

Fix order:

1. Compare config hashes.
2. Compare seeds and generator outputs.
3. Save a small dataset fixture from local and replay on server.
4. Add deterministic unit tests for SCM rollouts.
5. Do not report local-only numbers.
