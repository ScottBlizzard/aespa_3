# 审稿意见：A Forecast Is Not an Intervention: Active Causal Stress-Testing of Time-Series Foundation Models

---

## 总体评分

| 维度 | 分数（1-10） |
|------|-------------|
| 创新性 | 6 |
| 技术严谨性 | 5 |
| 实验充分性 | 4 |
| 写作清晰度 | 7 |
| 影响力与意义 | 6 |
| **综合推荐分** | **5 / 10（边界拒稿）** |

**推荐决定：Reject（可修改后重投）**

---

## 优点

### 1. 问题定位有价值
论文指出"预测准确性 ≠ 干预有效性"这一区别，在时序基础模型被广泛用于决策支持的背景下具有现实意义。将forecast error与do-trajectory error、treatment-effect error分开报告的框架思路是清晰的。

### 2. 写作诚实，主动披露边界
论文在Table 7中明确列出"supported claim"与"not claimed"，主动报告方法的失败案例（如regime switch holdout），这种诚实态度值得肯定，优于许多过度宣称的工作。

### 3. 多维度评估指标设计合理
将评估拆分为forecast error、do-trajectory error、treatment-effect error、false-claim rate、graph recovery五个轴，避免单一指标掩盖不同类型失败的问题。

---

## 主要缺陷

### 缺陷1：核心概念缺乏形式化，理论基础薄弱（严重）

论文的核心贡献——"forecast-intervention gap"——始终停留在直觉层面，缺乏严格的理论定义。

- **问题**：论文未给出在何种数据生成过程（DGP）假设下，observational forecast可以或不可以蕴含do-future的充要条件。Pearl的do-calculus、Rubin潜在结果框架均未被正式整合。
- **具体例子**：edited-context rollout被描述为"intentionally conservative"，但作者未证明在哪些识别条件下该方法是有效的，也未说明其与结构因果模型（SCM）的关系。
- **建议**：至少给出一个命题，形式化说明forecast-intervention gap存在的充分条件。

### 缺陷2：实验规模过小，结论的泛化性存疑（严重）

- 核心实验仅在**合成数据**上进行，五个机制族（common driver, proxy, delayed effect, regime switch, seasonal confounding）是人工设计的，规模极为有限。
- "Pooled Transformer"被定位为"strong TSFM-adjacent observational forecaster"，但其架构、参数量、训练数据均未详述，与真正的大规模预训练TSFM（如Chronos、TimesFM）的差距巨大。
- Chronos仅通过"univariate wrapper"评估，这严重限制了对其干预能力的评估公平性。
- EpiCF实验使用ABM生成的反事实，并非真实干预数据，作者虽然声明了这一点，但这使得"外部验证"的说服力大打折扣。

**数据问题示例**：
```
Table 2中，Pooled Tr. gated的false-claim rate精确为0.000，
这在任何真实场景中都极为可疑，暗示存在过拟合或
测试集规模过小的问题。
```

### 缺陷3：ACST方法的技术贡献有限（中等）

ACST的核心采集函数（式5）：

$$s_{\text{ACST}}(i) = \frac{|\hat{\tau}_i|}{E_{\text{forecast}}(i) + 0.05}$$

本质上是"预测效应大而预测误差小"的简单比值，与现有主动学习/主动因果发现文献相比，缺乏理论动机。

- 未与贝叶斯主动学习（如BALD）、信息增益类方法进行对比。
- 分母中的常数0.05是人工设定的，敏感性分析虽有提及但不充分。
- ACST-diverse的"diversity"如何定义？论文描述模糊。

### 缺陷4：Calibrated Gated Repair的机制不透明（中等）

- "gate"的具体实现（分类器类型、特征、训练方式）在主文中几乎没有描述。
- gated repair将false-claim rate从0.497降至0.000，降幅过于完美，缺乏对gate判断依据的分析（例如：gate是否仅仅记忆了训练集的干预幅度？）。
- 在regime switch holdout中，gate完全失败（false=1.000），说明gate的泛化性极差，但作者未深入分析gate的决策边界。

### 缺陷5：相关工作覆盖不足（轻微但值得注意）

- 未讨论**Difference-in-Differences**、**Synthetic Control**等经典因果推断方法在时序场景的应用。
- 未讨论**Granger causality**与do-intervention之间的本质区别（这与本文核心论点高度相关）。
- 引用了多篇2026年的arxiv论文（如Thumm and Chen 2026, Kougioulis et al. 2026, Mu et al. 2026），这些未发表工作的可靠性有待验证。

---

## 次要问题

1. **Figure 1 Panel A** 的散点图中，大多数点集中在左下角，regime switch的异常点视觉上过于突出，可能误导读者认为该现象主要由regime switch驱动。

2. **Table 3** 报告的mean do-error均在0.95以上，但false-claim rate却接近0，两者之间的矛盾未得到解释——do-error高但false-claim rate低，意味着repair在数值上仍然很差，只是方向正确？

3. **符号不一致**：$Y^{do}_{1:H}$在不同位置写法有细微差异。

4. **FI-Bench的规模**：每个mechanism family包含多少实例？训练/测试分割策略是什么？这些关键信息缺失。

---

## 对作者的建议

若希望修改后重投，建议：

1. **增加理论分析**：在何种SCM假设下edited-context rollout是合理的近似？给出至少一个正式命题。

2. **扩大实验规模**：
   - 增加更多真实世界干预数据集（如医疗RCT时序数据、经济政策数据）。
   - 对更多大规模TSFM进行完整评估（TimesFM、Moirai等）。
   - 增加FI-Bench中每个trap的实例数量并报告。

3. **深入分析gate机制**：提供gate的ROC曲线、混淆矩阵、以及gate失败案例的定性分析。

4. **与因果推断基线的比较**：将ACST与现有主动因果发现方法（如Tigas et al. 2022的方法）在相同设置下进行对比。

5. **Figure 3 (D)** 的EpiCF selector instability表明active selection可能有害，这一负结果应该在结论中得到更突出的讨论，而非仅作为"边界"提及。

---

## 总结

本文提出了一个有意义的问题框架，写作风格诚实且条理清晰。然而，在理论基础、实验规模和方法创新性方面均存在明显不足，目前难以支撑AAAI的发表标准。核心贡献FI-Bench和ACST的技术深度尚不充分，实验证据过度依赖简单合成场景。建议大幅扩展理论分析和实验验证后重投。