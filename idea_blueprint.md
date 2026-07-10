# AAAI_3 升级蓝图：A Forecast Is Not an Intervention

> Version: 2026-07-01  
> Target: AAAI 2027 / causal time series / trustworthy foundation models  
> Current phase: idea rewrite + literature-grounded experiment design  
> Core style: 反直觉主张 + 符合直觉的硬实验数据

---

## 0. North Star

这篇不应该写成普通的 "time-series foundation model + active causal discovery" 组合论文。更高上限的主张是：

> **A time-series foundation model can forecast the future without knowing what would change the future.**

换句话说，forecasting skill 不是 intervention competence。现有 TSFM 论文主要用 observational forecasting error、zero-shot performance 和 few-shot adaptation 证明模型有用，但这些指标只验证模型能延续历史相关性。部署中的许多问题问的不是 "what will happen next?"，而是 "what would happen if we intervened?"。这两个问题在时序系统里可以系统性分离。

这篇文章的任务不是证明 TSFM 一定懂因果，而是建立一个审计和主动 probing 协议：

```text
high observational forecast accuracy
        does not imply
accurate interventional effect / counterfactual trajectory
```

推荐英文题目：

> **A Forecast Is Not an Intervention: Active Causal Stress-Testing of Time-Series Foundation Models**

备选：

> **Forecasting Skill Is Not Intervention Competence in Time-Series Foundation Models**

中文题目：

> **预测能力不是干预能力：面向时序基础模型的主动因果压力测试**

---

## 1. 核心反直觉主张

### 1.1 领域默认

时序基础模型的主流评价逻辑是：

```text
如果模型 zero-shot / few-shot forecast 准，它学到了可泛化的时序结构。
```

这个默认在 forecasting 场景下合理，但在干预场景下不够。一个模型可以通过趋势、季节性、滞后相关和共同驱动因素获得很低的 forecasting error，却仍然把真正的干预目标、效应方向或效应传播路径判断错。

### 1.2 本文攻击的默认

本文攻击的不是 TSFM forecasting 能力，而是一个更隐蔽的推断：

```text
good forecast => useful intervention model
```

我们要证明这个推断会系统性失败：

> **Forecasting accuracy and interventional fidelity are separable evidence axes. High-forecasting, low-intervention regimes are exactly where TSFMs look most impressive but become unsafe as causal decision tools.**

### 1.3 两轴框架

定义两个证据轴：

```text
F: Forecast Skill
   observational rollout / zero-shot forecasting accuracy

I: Intervention Fidelity
   treatment-effect accuracy, counterfactual trajectory accuracy,
   intervention-target ranking correctness
```

危险区域是：

```text
high F, low I
```

这对应论文的 "Forecast-Intervention Gap"：

```text
FIG = normalized_interventional_error - normalized_forecasting_error
```

FIG 高说明模型看起来会预测，但一旦问 do-intervention，它的机制判断不可信。

### 1.4 这不是普通 causal discovery

普通 temporal causal discovery 关心从数据恢复 graph。本文关心一个更贴近 foundation model 的问题：

```text
When a pretrained forecaster is used as a representation or proposal model,
which intervention claims are actually supported?
```

因此论文对象不是 "训练一个新的 causal discovery model"。论文对象是：

1. 审计 frozen TSFM 是否把 forecasting correlation 当成 intervention mechanism。
2. 设计少量主动干预，让模型从 high-F/low-I 区域移出来。
3. 报告 intervention competence，而不是只报告 forecasting accuracy。

---

## 2. 文献定位

文献库已放在：

```text
papers/
papers/pdfs/
papers/paper_index.csv
papers/literature_review.md
papers/references.bib
```

### 2.1 TSFM 基础

Chronos、TimesFM、Moirai、MOMENT 等工作已经证明大规模预训练可以得到强 zero-shot / few-shot forecasting 能力。它们是本文的被审计对象和 representation backbone。

本文不和它们比谁 forecast 更准，而是问：

```text
Given similar forecasting accuracy, do these models preserve interventional effects?
```

### 2.2 时序因果发现基础

PCMCI、DYNOTEARS、TCDF、TECDI、RealTCD 等方法提供 temporal causal graph baselines。它们是因果发现对手，但多数不是 foundation forecasting model 的审计协议。

本文区别：

```text
they estimate causal structure;
we test whether forecasting representations support intervention claims.
```

### 2.3 直接对手

最重要的新对手是：

1. **CausalTimePrior**：生成 paired observational/interventional time series，训练 causal foundation models。
2. **Large Causal Models for Temporal Causal Discovery**：把 temporal causal discovery 做成 pretrained model。
3. **Temporal Causal PFN / TCPFN**：zero-shot temporal causal inference with reliability signals。

这些工作说明赛道已经出现。AAAI_3 必须避开 "我们也做 causal foundation model" 的普通路线。更好的差异是：

```text
They build causal foundation models.
We stress-test forecasting foundation models and expose the forecast-intervention gap.
```

### 2.4 主打空位

当前文献缺少一个清晰协议来回答：

```text
Can a high-performing TSFM be trusted for intervention selection,
and how many active probes are needed before its intervention claims become reliable?
```

这就是 AAAI_3 的位置。

---

## 3. 预期贡献

### Contribution 1: Forecast-Intervention Gap

提出并实证展示 high forecasting accuracy 与 intervention fidelity 可以系统性分离。

最强 Figure 1 应该展示：

```text
models with similar low forecast error
but sharply different treatment-effect / counterfactual error
```

这张图是论文的弹头。它必须让 reviewer 一眼看到：

```text
forecasting leaderboard is not an intervention leaderboard
```

### Contribution 2: FI-Bench

构建 **FI-Bench: Forecast-Intervention Benchmark**，包含 observational / interventional paired time series，用来同时评估：

```text
forecast skill
intervention fidelity
counterfactual trajectory accuracy
intervention-target ranking
active-probe efficiency
```

FI-Bench 不是泛泛合成数据集，而是专门制造 forecasting 与 intervention 分离的压力测试。

### Contribution 3: Active Causal Stress Testing

提出 **ACST: Active Causal Stress Testing**，用 frozen TSFM representation 选择最能暴露或修复 FIG 的少量干预。

目标不是 "主动干预一定找到完整真图"，而是更可证的 claim：

```text
With the same intervention budget, active probes reduce false intervention claims
and identify high-F/low-I regimes faster than random or uncertainty-only probing.
```

### Contribution 4: Claim Discipline for TSFM Deployment

给出 TSFM causal-use 的 claim ladder：

```text
forecast admissibility
interventional effect fidelity
target-selection reliability
counterfactual trajectory reliability
active-probe certified status
```

这让论文从 benchmark/method paper 提升为 trustworthy TSFM evidence paper。

---

## 4. Problem Formulation

给定多变量时间序列：

```text
X_{1:T} in R^{T x d}
```

存在 temporal SCM：

```text
X_j^t = f_j(Pa_j^{t-1:t-L}, epsilon_j^t)
```

一个 TSFM 给出 observational forecast：

```text
p_phi(X_{t+1:t+H} | X_{1:t})
```

一个 intervention query 是：

```text
a = do(X_i^t = x)       hard intervention
a = do(X_i^t <- X_i^t + delta)  soft intervention
```

真实 interventional rollout：

```text
X_{t+1:t+H}^{do(a)}
```

模型或 adapter 的 counterfactual forecast：

```text
\hat{X}_{t+1:t+H}^{do(a)}
```

核心指标：

```text
ForecastError = L(X_{t+1:t+H}, \hat{X}_{t+1:t+H})

InterventionError = L(X_{t+1:t+H}^{do(a)}, \hat{X}_{t+1:t+H}^{do(a)})

EffectError = || tau(a) - \hat{tau}(a) ||

FIG = z(InterventionError) - z(ForecastError)
```

预算约束：

```text
B interventions
```

主动选择：

```text
a* = argmax_a ExpectedFIGReduction(a) + beta * ExpectedFalseClaimExposure(a) - lambda * Cost(a)
```

---

## 5. FI-Bench 设计

FI-Bench 的目标不是覆盖所有真实世界，而是制造明确、可解释、可复现的 forecast/intervention 分离。

### 5.1 必须包含的机制

P0 机制：

1. **Common-driver trap**  
   两个变量都由隐藏或观测共同驱动，forecast 很准，但 intervention target 方向错。

2. **Proxy-variable trap**  
   proxy 比 true cause 更容易预测 outcome，但干预 proxy 没有效果。

3. **Delayed-effect trap**  
   短期 forecast 准，长期 intervention effect 错。

4. **Regime-switch trap**  
   观测期相关结构稳定，干预触发 regime change。

5. **Seasonal-confounding trap**  
   seasonality 同时解释 treatment 和 outcome，模型把季节性当成因果。

P1 机制：

6. nonlinear MLP SCM  
7. hidden confounder strength sweep  
8. hard / soft / time-varying intervention  
9. sparse vs dense temporal graph  
10. OOD mechanism shift

### 5.2 输出

每个 instance 输出：

```text
observational series
interventional twin series
temporal graph
lag structure
treatment effect
counterfactual trajectory
intervention metadata
forecast-intervention trap label
```

### 5.3 与 CausalTime / CausalTimePrior 的区别

CausalTime 重点是 realistic observational TSCD benchmark。CausalTimePrior 重点是生成 interventional priors 来训练 causal foundation models。

FI-Bench 的核心不同点：

```text
It is explicitly organized around forecast-intervention separability.
```

我们不只问 graph 是否恢复，而是问：

```text
Did a model with excellent forecasting accuracy make a false intervention claim?
```

---

## 6. 方法：ACST

方法名：

> **ACST: Active Causal Stress Testing for Time-Series Foundation Models**

### 6.1 Frozen TSFM as Audited Representation

使用 frozen TSFM：

```text
z_t = TSFM(X_{1:t})
```

候选 backbone：

```text
Chronos
TimesFM
Moirai
MOMENT
Lag-Llama / Timer 作为可选扩展
```

### 6.2 Lightweight Causal Probe

不要从零训练 causal foundation model。只训练轻量 probe：

```text
q_theta(tau, G, c | z_{1:T}, a)
```

输出：

```text
treatment effect distribution
counterfactual trajectory
target-ranking score
uncertainty
false-claim risk score
```

### 6.3 Active Probe Policy

候选 action space：

```text
variable i
time t
intervention type hard/soft
intervention magnitude delta
horizon H
```

P0 acquisition：

```text
score(a) =
  ExpectedEffectUncertaintyReduction(a)
  + alpha * ExpectedFIGReduction(a)
  + beta * EdgeOrientationGain(a)
  - lambda * InterventionCost(a)
```

P0 baselines：

```text
random intervention
forecast-uncertainty sampling
treatment-effect uncertainty sampling
PCMCI-guided intervention
LCM-guided intervention
```

P1 acquisition：

```text
false-claim seeking:
choose interventions likely to expose high-F/low-I claims
```

这个 acquisition 很适合第一张强图：主动 probing 不是只优化 performance，也是在找模型什么时候不该被信。

---

## 7. Baselines

### 7.1 Forecasting backbones

```text
Chronos
TimesFM
Moirai
MOMENT
small Transformer trained from scratch
random encoder
```

### 7.2 Temporal causal discovery

```text
Granger / VAR
PCMCI / PCMCI+
DYNOTEARS
TCDF
TECDI
RealTCD
Large Causal Models
```

### 7.3 Counterfactual / treatment effect

```text
CausalImpact / Bayesian structural time-series
Counterfactual Recurrent Network
Time Series Deconfounder
causal transformer / temporal treatment-effect model if feasible
```

### 7.4 Active design

```text
random
uncertainty sampling
Bayesian experimental design style acquisition
multi-fidelity active causal discovery if simulator fidelity is used
```

---

## 8. Experiments

### Experiment 1: Forecast-Intervention Gap

Question:

```text
Do TSFMs with strong forecasting accuracy make wrong intervention claims?
```

Plot:

```text
x-axis: observational forecasting error
y-axis: interventional effect error
color: trap family
```

Expected main result:

```text
Several TSFMs cluster at low forecasting error but high intervention error.
```

This is the paper's Figure 1.

### Experiment 2: Trap Family Breakdown

Question:

```text
Which causal traps create the largest gap?
```

Rows:

```text
common driver
proxy cause
delayed effect
regime switch
seasonal confounding
```

Columns:

```text
ForecastError
EffectError
CounterfactualError
TargetRankAccuracy
FIG
```

### Experiment 3: Active Probing Budget Curve

Question:

```text
Can active interventions reduce false intervention claims faster than random?
```

Budget:

```text
B = 0, 1, 2, 5, 10, 20
```

Metrics:

```text
EffectError
CounterfactualError
FalseInterventionClaimRate
FIG
Number of probes to reach safe threshold
```

### Experiment 4: TSFM Representation Ablation

Question:

```text
Does pretrained forecasting representation help after intervention probes?
```

Ablations:

```text
no TSFM
random encoder
small transformer
frozen TSFM
fine-tuned TSFM
TSFM + causal probe
TSFM + causal probe + active stress testing
```

Expected result should be precise:

```text
TSFM may not solve intervention zero-shot, but should need fewer probes
once paired intervention evidence is introduced.
```

If TSFM does not help, pivot:

```text
forecasting pretraining is insufficient for intervention transfer
```

That is still a strong negative result if cleanly shown.

### Experiment 5: Direct Competitor Audit

Compare against:

```text
CausalTimePrior / PFN-style model
Large Causal Models
TECDI / RealTCD
PCMCI / DYNOTEARS
```

The goal is not to beat every method on every graph metric. The key table should separate:

```text
forecasting skill
graph recovery
treatment effect
counterfactual trajectory
probe efficiency
```

### Experiment 6: Semi-Real Case Study

Use one lightweight semi-real domain:

```text
traffic sensor
electricity demand
air quality
```

Do not claim real ground-truth causality. Use semi-synthetic interventions and report:

```text
which intervention the model would choose
whether active probes revise the claim
where uncertainty remains
```

---

## 9. 必做图表

1. **Forecast-Intervention Gap scatter**  
   低 forecast error 与高 intervention error 同时出现。

2. **Trap family heatmap**  
   哪类机制让 TSFM 最容易产生 false intervention claim。

3. **Active probing budget curve**  
   B 越小，active stress testing 的优势越关键。

4. **Claim ladder table**  
   forecast admissibility 不推出 interventional fidelity。

5. **Counterfactual trajectory panel**  
   观测 forecast 准，但 do-trajectory 错。

---

## 10. Claim-Evidence Map

| Claim | Required evidence | Status |
|---|---|---|
| Forecasting accuracy is not intervention competence. | Figure 1 high-F/low-I examples across trap families and TSFMs. | Need experiment |
| Forecast-intervention gap is systematic, not a cherry-picked failure. | Trap-family sweep, seeds, TSFM backbones. | Need experiment |
| Active probes reduce false intervention claims faster than random. | Budget curve B=0..20. | Need experiment |
| TSFM representations are useful only after causal evidence is introduced. | Encoder ablation with and without intervention probes. | Need experiment |
| Existing causal/forecasting baselines own different evidence types. | Competitor table separating forecast, graph, effect, counterfactual. | Need experiment |
| Semi-real data supports relevance but not full ground truth. | One scoped case study with explicit limitation. | Need experiment |

---

## 11. Rejection Risks

### Risk 1: "This is just another synthetic benchmark."

Defense:

```text
FI-Bench is organized around a specific falsifiable phenomenon:
forecast-intervention separability.
```

Required evidence:

```text
Figure 1 must show high forecast accuracy coexisting with false intervention claims.
```

### Risk 2: "CausalTimePrior already does paired interventional time series."

Defense:

```text
CausalTimePrior provides priors for causal foundation models.
AAAI_3 audits forecasting foundation models and measures forecast-intervention gaps.
```

Required writing:

```text
Position CausalTimePrior as a direct foundation/opponent, not an ignored prior.
```

### Risk 3: "Foundation model is not necessary."

Defense:

Do not force the claim that TSFM is always necessary. The safer claim is:

```text
forecasting pretraining alone is not enough; with active interventional evidence,
some TSFM representations reduce the number of probes needed.
```

If results are negative:

```text
Use this as a stronger warning against causal deployment of TSFMs.
```

### Risk 4: "Intervention setting is unrealistic."

Defense:

Use three layers:

```text
synthetic traps for ground truth
semi-real interventions for relevance
explicit claim ladder for deployment boundaries
```

### Risk 5: "Too broad for 7 pages."

Defense:

Main paper should only tell one story:

```text
forecasting skill != intervention competence
active probes expose and reduce the gap
```

Everything else goes appendix.

---

## 12. 最小可投版本

P0 version:

1. Four TSFMs: Chronos, TimesFM, Moirai, MOMENT.
2. Five trap families.
3. Three causal baselines: PCMCI, DYNOTEARS, LCM.
4. Three active policies: random, uncertainty, ACST.
5. One semi-real case study.
6. Main metrics: ForecastError, EffectError, CounterfactualError, FIG, FalseInterventionClaimRate.

Do not spend P0 effort on latent concept visualization. That was attractive in the old blueprint, but it is not the main claim. If time remains, use latent analysis only to explain one failure mode.

---

## 13. Immediate Next Steps

1. Implement FI-Bench minimal generator:
   ```text
   common-driver, proxy, delayed-effect, regime-switch, seasonal-confounding
   ```

2. Build a black-box TSFM forecast wrapper:
   ```text
   Chronos first, then TimesFM/Moirai/MOMENT as feasible
   ```

3. Compute Figure 1:
   ```text
   ForecastError vs InterventionError
   ```

4. If Figure 1 is not strong, stop and redesign traps.

5. If Figure 1 is strong, implement ACST budget curve.

---

## 14. One-Sentence Paper Identity

> **This paper turns time-series foundation models from forecasters into objects of causal stress testing: it shows that accurate forecasts can hide false intervention claims, and that a small number of active probes can expose and reduce this forecast-intervention gap.**
