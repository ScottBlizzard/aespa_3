# N28 Closest-Work and Novelty-Collision Ledger

Date: 2026-07-11

## Purpose

This file records what prior work already owns, what it threatens in the
current manuscript, and what technical space remains available. It is a design
constraint for N28/N29, not yet a Related Work draft.

## 1. Active Search Owns the Discovery Objective

### Bayesian Optimal Active Search and Surveying

Garnett et al., ICML 2012.  
https://arxiv.org/abs/1206.6406

Owns:

```text
Select labels under a budget to uncover as many members of a target class as
possible. Separates active search from active surveying.
```

Threat:

```text
The current budgeted false-claim objective is a domain-specific active-search
utility. It cannot be claimed as a new objective.
```

Required response:

```text
Use active search as an explicit baseline and vocabulary. Novelty must begin at
the downstream use of actively discovered failures for correction/adaptation.
```

### Efficient Nonmyopic Active Search

Jiang et al., ICML 2017.  
https://proceedings.mlr.press/v70/jiang17d.html

Owns:

```text
Budget-aware, nonmyopic active search that balances exploration and
exploitation without a hand-tuned tradeoff parameter.
```

Threat:

```text
A fixed BICD weighted sum is methodologically weaker than established active
search and cannot be called principled without direct comparison.
```

Required response:

```text
Implement or adapt a standard nonmyopic/ENS-style baseline. Apply the BICD kill
criterion after repeated independent pools.
```

N33 response:

```text
Implemented Equation (7) as a full-candidate budget-aware sequential baseline.
The conditional marginal model is a Beta-smoothed k-NN classifier, matching the
paper's use of a rapidly updateable k-NN probability model. Each real label is
revealed before the next decision, and every budget receives its own remaining-
horizon trajectory. The official ICML PDF is stored locally under papers/pdfs/.
```

### Nonmyopic Multiclass Active Search with Diminishing Returns for Diverse Discovery

Nguyen and Garnett, AISTATS 2023.  
https://proceedings.mlr.press/v206/nguyen23d.html

Owns:

```text
Diversity-aware active search with multiple target classes and diminishing-
returns utility.
```

Threat:

```text
Adding a generic diversity term to failure discovery is not method novelty.
```

Required response:

```text
Treat failure-type coverage as an established discovery utility. Distinguish it
from deployment-risk reduction after correction.
```

### Uncertainty Herding: One Active Learning Method for All Label Budgets

Bae, Oliveira, and Sutherland, ICLR 2025.  
https://openreview.net/forum?id=UgPoHhYQ2U

Owns:

```text
An adaptive uncertainty-coverage objective that behaves like representation
coverage at low label budgets and uncertainty selection at high budgets, with
a greedy distribution-coverage guarantee.
```

Threat:

```text
"Interpolating search and support across budgets" is not by itself novel.
ICAS cannot be presented as the first general hybrid of informative and
representative active selection.
```

Required response:

```text
Cite and implement an adapted herding baseline. Keep novelty on cumulative
rare-failure discovery under a prefix-wise downstream correction certificate,
and evaluate the same queried intervention outcomes simultaneously as
discoveries and correction data. If a herding baseline matches ICAS on both
utilities, remove the method-novelty claim.
```

## 2. Active Testing Owns Bias-Corrected Evaluation

### Active Testing: Sample-Efficient Model Evaluation

Kossen et al., ICML 2021.  
https://proceedings.mlr.press/v139/kossen21a.html

Owns:

```text
Actively acquire expensive test labels, distinguish evaluation acquisition from
active learning, and correct the bias introduced by active test selection.
```

Threat:

```text
The paper cannot present search, prevalence estimation, and repair as an
unexplored single problem. Survey estimation already has a principled home.
```

Required response:

```text
Define three utilities explicitly: discovery, surveying, and adaptation. Use
active-testing estimators for survey claims instead of inventing a new one.
```

### ProEval: Proactive Failure Discovery and Efficient Performance Estimation

Huang et al., ICML 2026.  
https://arxiv.org/abs/2604.23099

Owns:

```text
Joint proactive failure discovery and performance estimation using GP
surrogates, Bayesian quadrature, and superlevel-set sampling.
```

Threat:

```text
Even combining discovery and performance estimation is no longer sufficient
novelty for AAAI 2027.
```

Required response:

```text
The missing axis must be downstream correction/adaptation under the same
actively selected labels, with a measured discovery--repair frontier.
```

## 3. Sampling-Bias Correction Is Established

### Asymptotic Optimality for Active Learning Processes

Zhan et al., UAI 2022.  
https://proceedings.mlr.press/v180/zhan22a.html

Owns:

```text
Active-learning sampling creates dataset shift and overfitting; importance-
weighted objectives can reduce the resulting bias.
```

Threat:

```text
"Active labels are biased training data" is not by itself a new observation.
```

Required response:

```text
Characterize the intervention-audit structure that makes discovery-optimal
selection repair-suboptimal, then compare unweighted, propensity-weighted, and
doubly robust correction.
```

### Optimal Sampling in Unbiased Active Learning

Imberg et al., AISTATS 2020.  
https://proceedings.mlr.press/v108/imberg20a.html

Owns:

```text
Unbiased active-learning risk estimation and sampling design.
```

Threat:

```text
Maintaining nonzero random support and query propensities is an established
statistical requirement, not an optional implementation detail.
```

Required response:

```text
The proposed dual stream must record propensities and include representative
support by construction.
```

### Accounting for Informative Sampling When Learning to Forecast Treatment Outcomes Over Time

Vanderschueren et al., ICML 2023.  
https://proceedings.mlr.press/v202/vanderschueren23a.html

Owns:

```text
Inverse-intensity weighting for time-varying treatment-outcome forecasting
under informative sampling.
```

Threat:

```text
The time-series/treatment setting already contains sampling-bias correction.
Domain vocabulary alone will not protect novelty.
```

Required response:

```text
Distinguish observational informative sampling from intervention-label
acquisition chosen to expose invalid edited-context claims.
```

## 4. Repair-Aware Acquisition Has Precedent

### Counterfactual Covering for Treatment-Effect Estimation

Wen et al., ICML 2025.  
https://proceedings.mlr.press/v267/wen25b.html

Owns:

```text
Factual and counterfactual covering radii in a treatment-effect risk bound,
plus greedy factual/counterfactual coverage maximization (FCCM) for acquiring
costly treatment outcomes.
```

Threat:

```text
Correction-oriented coverage for treatment-effect labels is already a direct
causal active-learning contribution. A support criterion for intervention
labels, even with a risk interpretation, is not enough to establish novelty.
```

Required response:

```text
Distinguish the query contract: FCCM chooses partially observed treatment-arm
outcomes to reduce PEHE, whereas one audit query here reveals a paired emitted
claim trajectory and is simultaneously scored as a rare failure. Keep novelty
on the discovery--correction conflict and constrained cumulative search. Cite
FCCM explicitly; do not present counterfactual coverage itself as new.
```

### Causal-BALD and Decision-Reliability Acquisition

Jesson et al., NeurIPS 2021; Sundin et al., ICML 2019.

Own:

```text
Counterfactual-uncertainty/overlap acquisition and Type-S treatment-decision
risk as active-learning criteria for treatment-effect models.
```

Threat and response:

```text
Acquiring labels for causal-estimator or decision reliability is established.
The remaining object must retain an explicit cumulative false-claim discovery
utility and evaluate correction on the same selected paired outcomes.
```

### Robust Active Label Correction

Kremer et al., AISTATS 2018.  
https://proceedings.mlr.press/v84/kremer18a.html

Owns:

```text
Expected-model-change acquisition for expensive label correction, with
importance weighting for sampling bias.
```

Threat:

```text
Expected repair value and importance weighting must be baselines, not presented
as newly invented ingredients.
```

Required response:

```text
Compare the dual-stream policy with expected-model-change acquisition. The new
object is the constrained combination of failure discovery and intervention-
readout correction.
```

### Active Learning for Decision-Making from Imbalanced Observational Data

Sundin et al., ICML 2019.  
https://proceedings.mlr.press/v97/sundin19a.html

Owns:

```text
Decision-reliability-aware acquisition for treatment-effect models, including
Type-S error as an active-learning criterion.
```

Threat:

```text
Using downstream decision or effect risk to acquire intervention data is not by
itself novel.
```

Required response:

```text
Retain failure-count discovery as a simultaneous nonmyopic objective and make
terminal correction risk an explicit constraint under the same audit budget.
```

### Constraint Active Search for Multiobjective Experimental Design

Malkomes et al., ICML 2021.  
https://proceedings.mlr.press/v139/malkomes21a.html

Owns:

```text
Expected Coverage Improvement for discovering diverse configurations that
satisfy thresholds on multiple design objectives.
```

Threat:

```text
The words constrained, multiobjective, or coverage do not establish novelty.
```

Required response:

```text
The constraint must concern the risk of a learner retrained on the adaptively
selected outcomes, not whether the queried configuration itself satisfies a
set of objective thresholds.
```

### Online A-Optimal Design and Active Linear Regression

Fontaine et al., ICML 2021.  
https://proceedings.mlr.press/v139/fontaine21a.html

Owns:

```text
Online A-optimal experimental design for active linear regression, minimizing
the trace of parameter covariance with theoretical regret guarantees.
```

Threat:

```text
Trace-covariance design and its linear-regression risk interpretation are
established; they cannot be claimed as the new method.
```

Required response:

```text
Treat A-optimal design as the correction-support certificate and baseline. The
new object is maximizing nonmyopic failure discovery while satisfying that
certificate at every audit-budget prefix.
```

## 5. Domain-Adjacent Failure Discovery Is Moving Fast

### HiBug2

Chen, Zhao, and Xu, ICLR 2025.  
https://proceedings.iclr.cc/paper_files/paper/2025/hash/fe96ca55e42f8087c4f2e3a06efc7ed1-Abstract-Conference.html

Owns:

```text
An automated error-slice discovery and model-repair loop that ranks low-
performing slices, queries additional pool data from those slices, and measures
repair on a disjoint held-out set.
```

Threat and required response:

```text
"Discover failures and use targeted new data for repair" is already occupied.
The remaining distinction is sequential cumulative rare-failure discovery
under an expensive paired-intervention query, while exactly those queried
outcomes train a correction readout subject to a prefix-wise support bound.
Compare objectives and query contracts explicitly rather than claiming the
first audit-to-repair loop.
```

### AuditDM

Liu et al., arXiv 2025.  
https://arxiv.org/abs/2512.16921

Owns:

```text
An active multimodal auditor that generates failure-inducing examples and uses
weakness-aligned generated/pseudo-labeled data to rectify target models.
```

Threat and required response:

```text
The broad audit--rectify narrative is not new. AuditDM synthesizes an expanded
annotation-free training set from cross-model disagreement; our narrower query
reveals an expensive paired intervention outcome from a fixed pool and is
simultaneously scored as a discovered false claim and reused for correction.
Novelty must rest on the conflict, finite separation, constrained same-label
protocol, and zero-retuning evidence, not on closing an audit loop.
```

### Cost-aware Discovery of Contextual Failures using Bayesian Active Learning

Parashar et al., CoRL 2025.  
https://proceedings.mlr.press/v305/parashar25a.html

Owns:

```text
Bayesian active learning for costly contextual failure discovery, with expert
feedback and explicit diversity across discovered failure scenarios.
```

Threat:

```text
Active, diverse, and cost-aware failure discovery is already established
outside intervention forecasting. Diversity or contextual failure labels alone
cannot supply the method novelty.
```

Required response:

```text
Make terminal correction risk part of the sequential state and constrained
objective. Evaluate the same queried outcomes simultaneously as discoveries
and as adaptation data under one budget.
```

### FATE-VLA

Kanwal et al., arXiv 2026.  
https://arxiv.org/abs/2606.02307

Owns:

```text
Active, diversity-aware failure discovery for embodied vision-language-action
models under an evaluation budget.
```

Threat:

```text
Domain-specific active failure discovery is now a recognizable pattern across
AI systems.
```

Required response:

```text
Lead with the audit-to-adapt conflict, not failure discovery itself.
```

## 6. External Physical Evidence

### Causal Chambers

Gamella et al., Nature Machine Intelligence 2025.  
https://doi.org/10.1038/s42256-024-00964-x

Owns/provides:

```text
Controlled physical systems, public observational/interventional datasets,
validated causal models, and a Remote Lab for prospective interventions.
```

Use in this project:

```text
Retrospective fixed-pool audit on public intervention runs first. Prospective
budgeted selection only if Remote Lab access is available. Hold out action
configurations and use repeated physical runs for distributional effects.
```

## 7. External Paired Policy Scenarios

### EpiCF-Bench

Mu et al., KDD 2026.  
https://arxiv.org/abs/2606.05692  
https://zenodo.org/records/20680219

Provides:

```text
Calibrated ABM factual/counterfactual trajectories for 158 U.S. counties,
168-day dynamic interventions, and separate single-policy and multi-policy
settings. The multi-policy release includes F-F, CF-F, F-CF, and CF-CF policy
combinations.
```

Use in this project:

```text
N43 performs a zero-retuning ICAS transfer on the single-policy trajectories.
The official multi-policy CSV is a materially harder interacting-intervention
domain and should be reserved for a later confirmation rather than treated as
another parameter setting. Neither release is real-world counterfactual ground
truth; both inherit the calibrated ABM's modeled causal structure.
```

## Remaining Novelty Space

The paper must occupy the intersection below; any smaller subset is already
covered by prior work:

```text
edited-context forecasting interface
+ expensive intervention outcomes
+ failure-search acquisition
+ downstream post-hoc correction or abstention
+ discovery-optimal tie-breaking/composition analysis
+ explicit deployment-mixture repair risk
+ propensity-aware representative support
+ synthetic mechanism control and real physical intervention evidence
```

The strongest defensible contribution target is:

```text
Characterize when and why discovery-optimal intervention audits produce poor
adaptation data, then provide a budget-allocation policy that preserves failure
yield while controlling held-out intervention-readout risk.
```
