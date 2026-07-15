# Prompt for GPT Pro

请把下面整段作为一次独立任务执行。不要在读完指定材料之前给结论。

## 零上下文假设

你是第一次接触这个项目。你没有看过论文、代码、实验报告、此前的 GPT
回复或我们之间的任何对话。不要假设你知道 `N43`、`reader`、`reserve`、
`correction` 等内部词汇的含义，也不要利用本 prompt 之外的历史聊天记忆。

固定入口如下：

```text
repository: https://github.com/ScottBlizzard/aespa_3
branch:     codex/algorithm-breakthrough-review
pull request: https://github.com/ScottBlizzard/aespa_3/pull/1
primer:     gptpro_algorithm_review/PROJECT_PRIMER.md
```

第一步必须完整阅读 `PROJECT_PRIMER.md`。它从任务定义开始解释 formal
objects、数据集、metrics、reader、baseline、N28--N64 时间线和哪些数据已经
被查看。遇到任何未定义缩写时必须回到原文件核对，不能按名称猜测。

---

你现在同时扮演四个角色：顶级 ML 算法研究者、学习理论研究者、严格的
ICLR/AAAI 审稿人、以及会主动否定弱 idea 的研究负责人。请对仓库
`ScottBlizzard/aespa_3` 中当前分支的论文做一次“算法突破级”重构评估。

论文当前标题是：

```text
Finding Failures Is Not Fixing Them:
The Discovery--Correction Conflict in Time-Series Intervention Audits
```

## 任务目标

当前论文作为 negative-result / principle paper 已经较强：严格内部评估为
novelty 8.2/10、significance 8.3/10、technical soundness 8.9/10、empirical
evidence 8.8/10、reproducibility 9.3/10，但 algorithmic contribution 只有
5.8/10。你的任务不是小修，不是再加一个 heuristic，也不是为了保住现有
写法。你可以推翻方法、中心 claim、理论对象和实验结构，目标是判断能否
形成真正有独立算法身份、上限显著更高的论文。

但请不要为了“必须有正向算法”而伪造贡献。若在信息约束和文献边界下没有
可信突破，请明确给出 no-go 结论，并说明怎样把 impossibility / abstention
结果做成更高上限的理论论文。

## 必须先读

严格按以下顺序阅读，并在最终回答开头列出实际读过的文件及缺失文件：

```text
gptpro_algorithm_review/PROJECT_PRIMER.md
gptpro_algorithm_review/README.md
gptpro_algorithm_review/ALGORITHM_FAILURE_MAP.md
aaai2027/paper.pdf
aaai2027/paper.tex
experiment_report.md
analysis/n63_final_decision_20260713.md
analysis/n63_post_n62_strict_review_20260713.md
analysis/n64_theory_flow_audit_20260713.md
theory_proofs.md
analysis/n61_linear_reader_separation_20260713.md
analysis/n62_linear_alignment_characterization_20260713.md
analysis/n45_novelty_collision_matrix_20260711.md
analysis/n55_closest_work_matrix_20260713.md
analysis/n56_adaptive_bias_collision_matrix_20260713.md
analysis/n60c_closest_work_boundary_20260713.md
analysis/n35_ens_confirmation_10pool_20260711.md
analysis/n41_icas_confirmation_20260711.md
analysis/n43_epicf_icas_transfer_policyfixed_20260711.md
analysis/n45_rcas_multi_confirmation_20260711.md
analysis/n48_correction_readout_robustness_20260712.md
analysis/feature_availability_contract_20260713.md
analysis/n50_feature_contract_sensitivity_20260713.md
analysis/n53_prefix_extendible_outcome_20260713.md
analysis/n53_effect_attainability_20260713.md
analysis/n55_partition_replay_20260713_decision.md
analysis/n58_honest_affine_20260713_decision.md
analysis/n59a_failure_decomposition_20260713.md
analysis/n59b_diws_20260713_decision.md
analysis/n59b_diws_theory_20260713.md
analysis/n60a_failure_experts_20260713.md
analysis/n60d_reuse_price_20260713.md
analysis/n59b_closest_work_and_claim_boundary_20260713.md
review/n49_integrated_strict_review_20260712.md
AAAI_3_CORE_AUDIT_20260713.md
```

## Part 0：先证明你理解了项目

在提出任何新算法、评价 novelty 或给 venue ceiling 之前，回答必须先给出
`Part 0: Project reconstruction`。这一部分必须用你自己的话完成，不能复制
primer，并包含：

1. 用不超过 12 句话从零解释任务：observational forecasting、edited-context
   claim、paired intervention query、audit budget 分别是什么；
2. 写出 `D(S)` 与 `R_g(S)`，解释为什么它们不是同一个 active-learning
   objective；
3. 分别说明 FI-Bench、EpiCF、Causal Chambers 在证据链中的角色和不能证明
   什么；
4. 准确复述 Proposition 1 与 N62 的 assumptions、结论和非结论；
5. 用一张表总结 ENS、ICAS、RCAS、CP-ENS、honest affine、DIWS、reuse-price
   各自试图解决什么、为什么失败；
6. 列出所有已经 viewed、只能用于 falsification 的结果，以及旧 N54 reserve
   的状态；
7. 给出你认为当前算法瓶颈的因果链，而不是简单罗列五个 weakness；
8. 列出仍然不确定或文件间可能矛盾的事实，并给出对应文件路径。

如果这一部分无法完成，必须停止算法设计并报告缺失材料。后续建议中第一次
出现任何内部缩写时都要给出全称，不能假设读者看过历史对话。

随后按需检查这些实现及对应测试：

```text
src/active_search_ens.py
src/information_constrained_search.py
src/radius_constrained_search.py
src/prefix_extendible_group_search.py
src/correction_certified_search.py
src/honest_affine_completion.py
src/dual_score_witness_search.py
src/reuse_price_frontier.py
src/linear_alignment.py
src/objective_separation.py
src/risk_constrained_audit.py
src/uncertainty_coverage_herding.py
src/correction_readouts.py
```

再检查本地 literature index，并独立检索截至你回答时的最新 primary
literature。必须给出可核验的论文链接、DOI 或 arXiv，不能只凭记忆声称
“first”。重点核对 active search、active testing and learning、adaptive data
collection/debiasing、active risk control、optimal/F-design、safe/constrained
active learning、causal/treatment-effect acquisition、failure-to-repair systems。

## 不能违反的事实与约束

1. 一个昂贵 query 才能揭示 paired intervention outcome；query 前不得使用
   hidden intervention outcome、false-claim label 或它们的派生量。
2. 核心问题要求同一批昂贵 outcome 同时计入 failure discovery，并作为
   declared correction procedure 可使用的 outcome labels。若你改变这一点，
   必须明确这是新问题，并重写 claim，而不是悄悄增加额外标签。
3. N43/N45/N48/N50 与 N53--N60 已经被查看，只能用于 diagnosis/falsification，
   不能作为新算法的 confirmatory evidence。
4. 旧 N54 reserve 仍然 sealed，不能因为 retrospective replay 看起来不错就
   打开。新算法必须先 preregister，再用新的 untouched family/domain 确认。
5. 服务器算力充足，但算力不能替代独立性、合法 query-time contract 和
   zero-retuning confirmation。
6. 当前已经失败或被占据的路线包括：纯 ENS、A-optimal ICAS、radius RCAS、
   completion-preserving/group support、honest affine anchor、DIWS、failure
   expert selection、reader-conditioned reuse-price method identity。
7. 已有文献已经占据：nonmyopic/constrained active search、informative-
   representative acquisition、active testing plus learning、A/D/E/G/F design、
   mixed-integer exact design、adaptive-data IPW/DR/W-decorrelation、active risk
   control、failure-to-repair。不能把这些已知组件的组合自动称作 novelty。
8. Proposition 1 只证明 standard ridge 下可任意分离；N62 只在明确的线性
   shared-eigenbasis 条件下给出 reader-direction alignment，不是 universal
   impossibility，也不自动导出算法。

## 你必须首先回答的根问题

不要直接设计模块。先判断下面哪一个才是真正可突破的 scientific object：

```text
A. transferable failure-score uncertainty;
B. correction-reader-aligned acquisition under adaptive sampling;
C. a certified discovery/correction frontier with abstention;
D. an impossibility or lower bound showing when dual-use labels cannot work;
E. a different object that you can define precisely and defend against closest work.
```

你可以选一个，也可以证明必须联合两个，但不能把五个都写成松散 pipeline。
请明确：新知识是什么、为什么反直觉、为什么 reviewer 会认为它不是已知方法
换场景。

## 候选算法的硬性输出格式

先提出 3--5 个彼此真正不同的候选 research identities。对每个候选都必须
完整给出：

1. 一句话中心 claim，且标注是 theorem、algorithm、empirical finding 还是
   combination；
2. 新 mathematical object 的精确定义和 objective/constraints；
3. query-time 可用输入，明确禁止的 hidden quantities；
4. 完整算法流程和足够实现的 pseudocode；
5. 至少一个可写进正文的 theorem statement、关键 assumptions、proof sketch，
   以及 theorem 不成立时的 counterexample；
6. computational complexity、solver/approximation/fallback/abstention 行为；
7. adaptive selection bias 如何处理，failure-score transfer error 如何表示；
8. 与最接近 5 篇工作的逐项差异，哪些组件是 borrowed，唯一剩余 novelty
   是什么；
9. 最小可行 retrospective falsification（只能否定，不能确认）；
10. fresh prospective experiment、预注册 gates、kill criteria；
11. 该候选若成功，algorithmic contribution、novelty、technical ceiling 各能
    到多少；若失败，应退回哪一个 paper identity。

然后用一张表排序，至少包含：

```text
novelty ceiling
theoretical defensibility
query-time legality
cross-family plausibility
expected empirical effect
closest-work collision risk
implementation cost
falsification speed
probability of surviving strict review
```

不要因为容易实现而优先。优先选择上限最高且逻辑最硬的方案。

## 对最高排名方案的完整蓝图

只选择一个最高排名方案，给出可以直接交给团队执行的完整设计：

### A. Paper identity

- 新标题；
- 一句话 thesis；
- 三条 contributions，不能超过三条；
- 哪些当前 claim 保留、删除、降级或反转；
- 为什么这不再是 benchmark paper，也不只是 negative-result paper。

### B. Formal problem

- notation、estimand、deployment distribution/groups；
- discovery utility 与 correction target/risk；
- reader/hypothesis class；
- score uncertainty/adaptation model；
- budget、prefix/terminal semantics；
- realizability、misspecification、stability 与 identifiability assumptions；
- 明确哪些 assumptions 可在 query time 检验。

### C. Algorithm

- 模块必须少而硬；每个模块写清 motivation、design、technical advantage；
- 给出完整 pseudocode 和关键 equation；
- 说明它为何不是 ENS + known certificate + weighted sum；
- 说明没有可行安全改进时如何 abstain/return a certificate，而不是强行输出；
- 给出 complexity 和工程实现路径，指出当前哪些文件可复用、哪些必须重写。

### D. Theory package

至少给出 2 个互相衔接的 theorem targets：

1. 一个 characterization/lower bound，说明 dual-use acquisition 何时可行或
   不可行；
2. 一个 algorithmic guarantee，分离 intrinsic reuse price、score-estimation
   regret、adaptive-sampling cost 和 misspecification slack。

写出 theorem 的正式陈述、proof skeleton、最危险的 lemma、已知文献可能
直接覆盖的部分，以及无法证明时应该怎样收窄而不变成 trivial claim。

### E. Preregistered experiment plan

必须覆盖并公平比较：ENS、random、mechanism/policy stratification、exact
group k-center、static A/D/G 或 F-design、failure-mass/uncertainty herding、
以及与你 assumptions 匹配的 adaptive-data baseline。若删掉某个 baseline，
给出技术理由。

设计应包括：

- development、calibration、retrospective falsification、fresh confirmation 的
  完全隔离；
- 至少一个 untouched generator family 或真正独立的 physical/field
  acquisition-ranking domain；
- budgets、top-level independent units、seeds 与 hierarchical uncertainty；
- discovery、pooled correction、worst-group correction、continuous effect error、
  calibration、coverage/certificate validity、runtime；
- 每一条 paper claim 对应的 experiment/figure/table；
- 所有 pass/fail thresholds；
- 任何单一 key budget 失败时是否判整个 method 失败；
- zero-retuning rule 和停止规则。

不要用“多跑几个数据集”替代独立性设计，也不要用平均 improvement 掩盖
某个预算或某个 family 被 static design Pareto-dominate。

### F. Red-team review

最后切换成最严格审稿人，给出：

1. 最可能导致 reject 的 10 个问题，按严重度排序；
2. 哪些问题必须在跑 fresh experiment 之前解决；
3. 哪个结果一旦出现就应该立刻放弃该算法；
4. 哪个 positive result 才足以把 algorithmic contribution 从 5.8 提升到
   8+；
5. 最终推荐：`GO`、`GO_AFTER_THEORY_GATE`、`PIVOT_TO_IMPOSSIBILITY` 或
   `STOP_METHOD_LINE`，只能选一个。

## 写作要求

- 用中文回答，公式、算法名和 pseudocode 可用英文；
- 必须具体到 equation、assumption、baseline、split、threshold 和文件改动；
- 不要说“可以考虑”“加强理论”“增加实验”这类无执行含义的话；
- 对任何 novelty 判断给出最近工作的可核验引用；
- 清楚区分 repository evidence、你的 inference、以及尚待新实验验证的
  hypothesis；
- 可以严厉否定现有路线，但必须给出可执行的下一步或严格 no-go 证明路径。

最终答案应当让团队无需再追问“下一步具体做什么”，同时也不允许团队在
理论 gate 未过时直接消耗新的 sealed data。

---
