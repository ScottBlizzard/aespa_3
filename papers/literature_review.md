# Literature Review for AAAI_3

> Working title: **A Forecast Is Not an Intervention**  
> Thesis: forecasting accuracy and intervention fidelity are separable evidence axes for time-series foundation models.

---

## 1. Time-Series Foundation Models

Chronos, TimesFM, Moirai, and MOMENT establish the modern TSFM setting: large models pretrained across heterogeneous time-series corpora can perform strong zero-shot or few-shot forecasting. These works own the forecasting side of the story.

What they do not settle:

```text
Whether a pretrained forecaster preserves interventional effects,
selects correct intervention targets, or produces reliable counterfactual trajectories.
```

AAAI_3 should treat these models as audited objects, not as direct forecasting competitors.

Reviewer-facing boundary:

```text
We do not claim TSFMs are poor forecasters.
We claim forecasting evidence is insufficient for intervention claims.
```

---

## 2. Temporal Causal Discovery

PCMCI, DYNOTEARS, TCDF, TECDI, and RealTCD provide graph-recovery baselines. PCMCI is a standard conditional-independence family baseline. DYNOTEARS is the main score-based dynamic Bayesian network baseline. TCDF is an early neural temporal causal discovery baseline. TECDI and RealTCD are particularly important because they incorporate interventional data or domain knowledge in temporal settings.

What they own:

```text
temporal causal graph recovery
lagged edge detection
some use of interventional or domain data
```

What AAAI_3 can still own:

```text
forecast-intervention separability in pretrained forecasters
active stress testing of TSFM intervention claims
false intervention claim rate under high forecast accuracy
```

Reviewer-facing boundary:

```text
This is not a new graph-recovery-only paper.
Graph metrics are reported because they are necessary baselines, but the central metric is the forecast-intervention gap.
```

---

## 3. Direct Causal Foundation Model Opponents

The sharpest direct opponents are CausalTimePrior, Large Causal Models for Temporal Causal Discovery, and Temporal Causal PFN-style work.

### CausalTimePrior

CausalTimePrior introduces synthetic temporal SCM priors with paired observational and interventional time series for training causal foundation models. This directly overlaps the old AAAI_3 blueprint's TS-DoBench idea.

Required repositioning:

```text
Do not claim novelty only from paired observational/interventional generation.
Claim novelty from forecast-intervention stress testing and active auditing of forecasting FMs.
```

### Large Causal Models

Large Causal Models make temporal causal discovery itself a pretrained single-pass model. This owns the "foundation model for temporal causal discovery" phrase.

Required repositioning:

```text
Do not pitch AAAI_3 as just another temporal causal foundation model.
Pitch it as a claim audit for existing forecasting foundation models.
```

### Temporal Causal PFN / TCPFN

TCPFN-style work pushes zero-shot temporal causal inference and reliability signals. This creates pressure on any claim that AAAI_3 is the first causal foundation model for time series.

Required repositioning:

```text
The paper's object is not causal PFN training.
The object is whether forecasting FMs support intervention claims and how active probes change that status.
```

---

## 4. Counterfactual Time-Series and Treatment Effects

CausalImpact, CRN, Time Series Deconfounder, and related treatment-effect models own important parts of counterfactual time-series estimation. They are relevant baselines for treatment-effect and counterfactual-trajectory metrics.

What they own:

```text
post-intervention effect estimation
sequential treatment-effect modeling
counterfactual response prediction
```

What AAAI_3 can still own:

```text
auditing pretrained TSFM representations under paired do-intervention stress tests
active probes that expose high-forecast/low-intervention regimes
```

---

## 5. Active Causal Discovery and Experimental Design

Active causal discovery and Bayesian experimental design papers provide acquisition-function foundations: choose interventions that reduce graph uncertainty, identify optimal interventions, or trade off cost/fidelity.

AAAI_3 should borrow these ideas but not overclaim novelty in active causal discovery itself.

Novelty should be stated as:

```text
active causal stress testing of TSFM intervention claims
```

not:

```text
first active causal discovery method
```

---

## 6. The Paper's Clean Gap

The final gap is:

```text
Existing TSFMs prove forecasting skill.
Existing temporal causal discovery methods estimate graphs/effects.
Existing causal foundation models train directly for causal tasks.

AAAI_3 asks a different evidence question:
When does a forecasting foundation model make false intervention claims,
and how quickly can active probes expose or reduce that gap?
```

This gap is strong only if Figure 1 is strong:

```text
low forecast error + high intervention error
```

If that separation is weak, the project should not proceed with the current main claim.

---

## 7. Baseline Priority

P0 baselines:

```text
Chronos
TimesFM
Moirai
MOMENT
PCMCI
DYNOTEARS
Large Causal Models
random intervention
uncertainty intervention
```

P1 baselines:

```text
TECDI
RealTCD
TCDF
CausalImpact
CRN
CausalTimePrior / PFN-style causal model
```

P2 background only:

```text
CauseMe
TimeGraph
temporal causal discovery surveys
general active causal discovery theory
```
