# AAAI_3 核心技术审计与整改门槛

> 审计日期：2026-07-13  
> 审计对象：D:\AAAI_3 当前工作树中的论文、代码、测试、正式输出、聚合结果与复现材料  
> 当前论文：aaai2027\paper.tex / aaai2027\paper.pdf  
> 用途：投稿前技术审计、证据分级、整改排期与项目放行  
> 性质：审稿人式风险评估，不是编辑决定，也不把本地自审记录等同于外部预注册

## 1. 执行摘要

AAAI_3 当前版本的核心结论总体成立，且在五个被比较项目中属于当前投稿稳健度较高的一篇。最安全、最有证据支撑的主张是：

> 在本文给定的同预算、同一批昂贵干预标签既用于发现错误又用于训练下游 correction readout 的协议中，最大化 false-claim discovery 与获得代表性、可迁移的 held-out correction evidence 是不同目标；两者可以在一个指定学习器下任意分离，并在本文受控实验与 EpiCF 策略场景中呈现稳定的经验冲突。

本次复核没有发现会直接推翻这一 scoped claim 的代码错误或数值矛盾：

- 2026-07-13 在当前工作树重跑项目测试，结果为 64 passed。
- N43 正式输出验证通过：15 个 fold-model 文件、1,800 条记录、120 个互不重叠的 correction-test counties。
- N45 单策略发展阶段验证通过：15 个文件、720 条记录。
- N45 多策略确认阶段验证通过：15 个文件、1,080 条记录、120 个互不重叠的 correction-test counties。
- N48 固定选择重放验证通过：15 个文件、1,440 条记录；240 组 strategy-budget-fold-model selected-key 序列与 N45 完全一致。
- 论文中 N43、N45、N48 的核心均值、区间与存储的聚合 CSV 一致。
- 8 页 paper.pdf 已全页渲染核查，未见裁切、重叠、缺字、空白页或不可读图表。

当前最重要的风险不是“结果是否跑出来”，而是“这些结果能支持多宽的结论”：

1. EpiCF 推断只有五个顶层 county folds；三组 model seeds 位于 fold 内，不能把 15 个 fold-model units 当作 15 个独立外部环境。
2. N43 single-policy 与 N45 multi-policy 使用相同的 county role partition；N45 是同一 EpiCF/ABM 生态中的 outcome-sealed policy shift，不是第二个完全独立的新域。
3. N48 使用同一 N45 selections 和同一 correction-test folds，是有价值的 post-confirmation learner sensitivity，不是新的外部确认。
4. EpiCF acquisition representation 会编码 counterfactual scenario 在 anchor 之前的轨迹与模拟状态。代码没有读取未查询的 anchor 后标签，但“这些前缀信息在何时、以何种成本可得”必须形成明确的 feature-availability contract。
5. 当前 Git 提交远早于绝大多数核心结果；N43/N45/N48 原始 JSON、验证脚本、聚合文件和最终论文尚未形成一个可验证的提交快照，且没有完整环境锁、EpiCF 自动下载与 checksum。

综合判断：**Weak Accept / Borderline Accept for AAAI，前提是完成发布级 P0 封装并继续保持当前谨慎措辞。** 这是一篇证据纪律较强的负结果/审计原则论文，不是通用不可能性定理，也不是已经验证成功的通用 selector。

---

## 2. 审计范围、证据边界与状态标签

### 2.1 已检查材料

- 主论文与 8 页 PDF：
  - aaai2027\paper.tex
  - aaai2027\paper.pdf
- 理论与主张审计：
  - theory_proofs.md
  - analysis\n47_claim_evidence_audit_20260712.md
  - review\n49_integrated_strict_review_20260712.md
- N43：
  - analysis\n43_epicf_icas_transfer_preregister_20260711.md
  - analysis\n43_epicf_icas_transfer_policyfixed_20260711.md
  - analysis\n43_epicf_icas_transfer_policyfixed_20260711.json
  - analysis\n43_epicf_icas_transfer_policyfixed_20260711_contrasts.csv
  - scripts\validate_n43_formal_outputs.py
- N45：
  - analysis\n45_radius_certified_search_preregister_20260711.md
  - analysis\n45_rcas_single_development_20260711.md
  - analysis\n45_rcas_multi_confirmation_20260711.md
  - analysis\n45_rcas_multi_confirmation_20260711.json
  - analysis\n45_rcas_multi_confirmation_20260711_contrasts.csv
  - analysis\n45_multi_policy_failure_diagnosis_20260711.md
  - scripts\validate_n45_formal_outputs.py
- N48：
  - analysis\n48_correction_readout_robustness_preregister_20260712.md
  - analysis\n48_correction_readout_robustness_20260712.md
  - analysis\n48_correction_readout_robustness_20260712.json
  - analysis\n48_correction_readout_robustness_20260712_contrasts.csv
  - scripts\validate_n48_readout_outputs.py
- 核心实现：
  - src\objective_separation.py
  - src\evaluate_epicf_icas_transfer.py
  - src\evaluate_epicf_external.py
  - src\epicf_multi_policy.py
  - src\evaluate_pooled_transformer.py
  - src\information_constrained_search.py
  - src\radius_constrained_search.py
  - src\correction_readouts.py
- 数据契约与复现材料：
  - external\epicf\data_dictionary.csv
  - scripts\run_n43_epicf_icas_transfer_4090.sh
  - scripts\run_n45_public_mirror.sh
  - scripts\run_n48_epicf_readout_robustness_4090.sh
  - aaai2027\ReproducibilityChecklist.tex
  - README.md
  - .gitignore

### 2.2 本次没有完成的事项

- 没有从零重新训练全部 GPU 模型；本次验证的是本地存储正式输出、聚合逻辑、selected-key 一致性与测试套件。
- 没有在全新第三方环境完成端到端复现。
- 没有进行新的全网 prior-art 搜索；原创性判断以当前论文、项目本地文献账本和可见实验边界为准。
- 没有把本地日期或文件修改时间视为可信的外部预注册时间戳。

### 2.3 状态标签

- **Supported**：现有代码、正式输出与论文表述直接支持。
- **Supported within scope**：在明确的数据、学习器、指标、预算与 split 协议内成立。
- **Weak / confounded**：观察到稳定信号，但存在替代解释或证据层级被高估的风险。
- **Not established**：现有证据不足以支持强表述。
- **Not independently verifiable**：本地材料有记录，但当前 Git/外部时间戳不足以让第三方独立核验过程顺序。

---

## 3. 当前已经成立、应保留的结果

### 3.1 有限任意分离命题成立，但必须保留“指定学习器”限定

论文的 Proposition 1 构造 B 个 false probes 与 B 个 representative probes。所有 false probes 是唯一 discovery-optimal set；coordinate-lookup correction learner 在未观察代表性坐标时具有 M² 风险，而代表性集合风险为零。取 M 大于 sqrt(G) 即得到任意加性 gap。

代码与测试对这一构造进行了可执行核对：

- src\objective_separation.py 实现有限池、discovery utility、lookup risk 和 discovery optima 枚举。
- src\test_objective_separation.py 验证多个预算下 discovery optimum 唯一，且风险 gap 为 scale²。
- theory_proofs.md 明确把该结论限定为 specified-learner existence result。

因此可以保留：

> 对任意预算和目标 gap，存在一个有限问题，使唯一 discovery optimum 对指定 coordinate-lookup learner 的 correction risk 任意差于同预算代表性集合。

不能升级为：

> 对所有 correction learners、所有数据分布或所有 active search policies 都存在不可避免的任意 gap。

### 3.2 受控 FI-Bench 中的 discovery-correction frontier 有重复证据

N35/N41 支持以下受控结论：

- 五个独立训练的 forecasters，每个包含十个 pool，形成 50 个 model-pool units。
- ENS 是强的 horizon-aware nonmyopic active-search baseline，不是弱 posterior 排序。
- ENS 在 discovery 上接近饱和，但相对 k-center 在高预算显著增加 held-out correction risk。
- ICAS 在受控 N41 中通过 scoped binary-risk gate，同时 continuous trajectory error 已在正文中明确限定为 mixed。

论文已经把“50 pools”写成 nested within five models，而没有当作 50 个独立模型。这一统计边界应继续保留。

证据位置：

- analysis\n35_ens_confirmation_10pool_20260711.md
- analysis\n35_ens_contrasts_10pool_20260711.md
- analysis\n41_icas_confirmation_20260711.md
- aaai2027\paper.tex

### 3.3 N43 支持“零调参线性 support certificate 的外部失败”

N43 的正式 grid 与验证器支持：

- 5 个 outer folds × 3 个 model seeds，共 15 个 fold-model units。
- 每个 fold 中 train/development/pool/test county roles 完整且互斥。
- 五个 correction-test folds 两两不重叠，合计 120 个 test counties。
- 正式输出策略、预算、候选数、记录数、有限指标与 selected prefix 均满足冻结协议。
- ICAS 相对 k-center 的 discovery gain 为 1.67/2.93/5.00/8.40，四个 hierarchical intervals 均高于零。
- primary gated false-claim excess 只在 B=20 通过 +0.02 gate；整体 transfer gate 失败。

安全结论：

> 在本文冻结的 EpiCF single-policy 协议中，来自 FI-Bench 的 average-information constrained search 在不重调 acquisition 参数时保留 discovery gain，但没有获得 all-budget correction control。

该结果不是“ICAS 普遍无效”，也不是“线性信息设计在任何 correction learner 下均失败”。

### 3.4 N45 支持“worst-support radius 仍未获得 all-budget transfer”

N45 的证据链是清楚的：

1. single-policy folds 已经用作 development diagnostic，不再被称为新确认；
2. RCAS 通过 development gate 后才进入 multi-policy；
3. multi-policy selection outcomes 在本地协议中标记为 untouched；
4. confirmation gate 失败后停止继续 selector/factor 开发。

在 N45 multi-policy 中，相对 policy-stratified k-center：

- discovery gain 为 +1.53/+5.00/+13.80/+28.53；
- 四个 discovery intervals 的下界均高于零；
- pooled false-claim excess 为 +0.014/+0.011/+0.032/+0.034；
- worst-policy excess 为 +0.064/+0.015/+0.039/+0.051；
- trajectory RMSE 四个预算均未改善；
- B=120 时 failure-mass herding 在点估计上同时获得更多 discovery 和更低 binary/trajectory risk。

这些数值与 analysis\n45_rcas_multi_confirmation_20260711_contrasts.csv 一致。

安全结论：

> 在冻结的 EpiCF interacting-policy study 中，RCAS 保留显著 discovery gain，但没有通过预声明的 pooled、worst-policy 与 trajectory all-budget correction gates。

### 3.5 三个 failure diagnostics 是伴随证据，不是因果识别

N45 的失败同时伴随：

- pure radius support 在高预算下对 primary reader 仍 correction-poor；
- RCAS selection 向 failure-rich CF-F policy 倾斜；
- 随预算增加出现 5/18/23/25 个 fallback queries。

论文已经使用 “accompanied by three observable diagnostics”，而没有写成 “caused by” 或 “traced to”。这一措辞正确。

可以保留：

> 失败与 support mismatch、policy imbalance 和 infeasible-prefix fallback 同时出现。

不能写成：

> 三者已经被当前观察性诊断证明是 N45 failure 的独立因果机制。

### 3.6 N48 有效排除了“只是一种 gated-ridge 读出器现象”的简单解释

N48 的正式验证器确认：

- 每个策略/预算/fold/model 的 selected keys 与 N45 完全一致；
- 六种 readouts 读取相同 queried trajectories；
- correction test folds 与 N45 相同；
- 240 个 selected-key sequences 全部精确重放；
- discovery count 在不同 readout 间保持一致。

五种 readouts 满足预声明 cross-readout conflict rule：

- ridge
- gated ridge
- standardized 5-NN
- ExtraTrees
- gated ExtraTrees

radius-aligned 1-NN 在低预算改善 correction，但 B=120 反转：

- RMSE excess +0.061，95% interval [0.016, 0.110]
- worst-policy false-claim excess +0.060，95% interval [0.023, 0.094]

因此可以保留：

> 固定 selection 的 adverse correction pattern 不只出现在 gated ridge；learner dependence 是结构化的，且 certificate-aligned 1-NN 在低预算表现更好但没有获得 all-budget control。

### 3.7 物理实验支持 audit premise，而不是 active-policy ranking

Causal Chambers 结果支持：

- 观察预测误差接近的 residual TCN seeds 可以对同一 measured actuator pulse 给出不同符号与幅度；
- 该现象在第二个 complete walk holdout 与 fresh seeds 上再次出现；
- 实验使用 pre-pulse steady-state reference，不是 individual no-pulse counterfactual。

论文明确写出：

> The physical study supports the premise, not the active-policy ranking.

这是当前最安全的范围。物理实验没有比较 ENS、k-center、ICAS 或 RCAS 的 acquisition ranking。

---

## 4. 核心风险一：只有五个顶层 EpiCF county folds

### 4.1 直接证据

N43、N45 与 N48 均使用：

- split seeds 0–4；
- model seeds 0–2；
- 五个互斥 test folds；
- 每个 test fold 24 counties；
- 合计 120 test counties。

聚合脚本 scripts\summarize_n43_epicf_icas_transfer.py 先按 fold resample，再在 fold 内 resample model seeds。这个层级方向是合理的，且没有把 648 test trajectories 当作独立重复。

### 4.2 风险是什么

15 个 fold-model units 并不等于 15 个独立外部部署环境：

- 顶层外推单元只有五个 folds；
- 三个 model seeds 是相同 fold 内的训练随机性；
- folds 来自同一 153-county universe；
- 非 test county 会在不同 folds 间重新分配到 train/development/pool，数据生态并非五个互不相关研究。

因此很窄的 hierarchical intervals 主要反映当前 EpiCF county universe 与训练随机性，不覆盖：

- 不同 ABM；
- 不同疾病或地区生成机制；
- 不同 policy ontology；
- 不同数据处理管线；
- 真实部署的人群与制度变化。

### 4.3 对论文主张的影响

Supported：

> 在五个 disjoint EpiCF test folds 上，当前策略比较具有 fold-level replication。

Not established：

> 该 ranking 已经跨多个独立 external domains 得到确认。

### 4.4 整改要求

P0：

- 在 Methods/Limitations 中始终写清 five top-level folds，而不是只写 15 units。
- 表格和 caption 保留 fold/model hierarchy。
- 不把 model seeds 称为外部复制。

P1：

- 对核心 N45 contrast 增加 leave-one-fold-out stability 表或 forest plot。
- 报告五个 fold-level point estimates，让读者看到结论是否由单一 fold 驱动。
- 对主要 headline matrix 补充 family-wise 或 simultaneous sensitivity，或明确当前 intervals 是逐 cell 的 nominal 95% intervals。

### 4.5 放行门槛

只要五个 fold 的方向没有被一两个 fold 完全驱动，并且论文继续把结论限定为 evaluated EpiCF protocol，该风险不构成当前 AAAI 稿件的致命问题。

---

## 5. 核心风险二：N43 到 N45 是 policy shift，不是独立新域

### 5.1 直接复核结果

本次逐一比较 N43 single-policy 与 N45 multi-policy 的 15 个正式 JSON：

- train_counties：15/15 units 完全相同；
- development_counties：15/15 完全相同；
- pool_counties：15/15 完全相同；
- test_counties：15/15 完全相同；
- partition seed 均为 20260711。

变化的是 EpiCF policy setting：

- N43：single-policy factual/counterfactual treatment complement；
- N45：school × occupation 的 CF-F、F-CF、CF-CF interacting-policy scenarios。

### 5.2 正确的证据身份

N45 multi-policy 可以合理称为：

- outcome-sealed interacting-policy confirmation；
- 同一 county universe 中的 prospective policy-shift test；
- 对 single-policy failure 后更换 support hypothesis 的一次冻结检验。

它不应被描述为：

- 第二个完全独立的数据来源；
- 独立 ABM replication；
- 与 N43 没有共享 county/context information 的新域。

### 5.3 对结论的影响

当前证据支持：

> 两种不同 support hypotheses 在同一 EpiCF 生态的两类 policy settings 中都未获得 all-budget correction transfer。

当前证据尚不支持：

> discovery-correction ranking 已在两个相互独立的 external domains 中复制。

### 5.4 整改要求

P0：

- 在论文和图 2 caption 中持续使用 “single-policy” 与 “interacting-policy” 之分。
- 在数据划分说明中增加一句：N43 与 N45 共享 county partition，但 N45 policy outcomes 在 N45 决策前保持 sealed。
- 避免把 “two EpiCF policy settings” 简写为 “two external domains”。

P1：

- 若要提高到更强 general-ML ceiling，需要一个真正不同的 acquisition-ranking domain：不同 simulator、不同干预系统或真实可重复干预池。
- 新域必须比较 search 与 representative/correction ranking，而不能只再次验证 forecast-intervention premise。

---

## 6. 核心风险三：N48 是同一 test selections 上的事后稳健性

### 6.1 直接证据

analysis\n48_correction_readout_robustness_preregister_20260712.md 明确写出：

- 数据、folds、model seeds、anchors 与 budgets 与 N45 相同；
- selected-key sequences 必须精确重放；
- N48 是 learner sensitivity，不是新的 external confirmation。

scripts\validate_n48_readout_outputs.py 又实际验证了这一点：

- 15 个 N48 files；
- 1,440 条 records；
- 240 个 N45 selected-key sequences 被重放；
- test folds 与 N45 一致。

### 6.2 N48 真正解决了什么

N48 解决的是：

> N45 的 correction failure 是否只由 primary gated-ridge reader 的特定 inductive bias 造成？

答案是：不能用这一简单解释覆盖全部结果，因为五种 readouts 满足预声明 conflict rule；但 radius 1-NN 的低预算改善同时表明 ranking 不是 learner-independent。

### 6.3 N48 没有解决什么

N48 没有提供：

- 新 test counties；
- 新 EpiCF outcomes；
- 新数据生成机制；
- 新 acquisition decision；
- 独立于 N45 test-domain inspection 的第二次确认。

即使 N48 memo 在查看 N48 readout outcomes 前写成，它仍然发生在 N45 test selections 已经被分析之后。

### 6.4 论文当前措辞

论文使用 “post-confirmation, predeclared fixed-selection sensitivity” 和 “replays identical selected keys”，这一措辞基本正确。

必须继续避免：

- “N48 independently confirms N45”；
- “six independent confirmations”；
- “five of six readers prove learner-general failure”。

### 6.5 整改要求

P0：

- 摘要、结果、caption、结论均保留 fixed-selection sensitivity 身份。
- 把 “five readers support” 与 “five independent studies confirm” 严格区分。

P1：

- 如需真正的 cross-reader confirmation，应在一个新 domain 或新 sealed test block 中，在查看任何 reader result 前冻结 readout family 与 decision rule。

---

## 7. 核心风险四：EpiCF feature availability / timing contract 尚未闭合

### 7.1 代码实际使用了什么

EpiCF multi-policy 的输入链如下：

1. src\epicf_multi_policy.py 的 raw_multi_arrays 将 group[scenario] 的模拟 cases、policy sequence、人口/年龄/移动信息与 scenario-specific susceptible/exposed/recovered/dead states 组合成 scenario trajectory。
2. src\evaluate_epicf_external.py 的 EpiCFInstance.do_context 返回 do_series 在 anchor 之前及 anchor 当日的全部前缀。
3. src\evaluate_pooled_transformer.py 的 direct_rollout_feature 同时编码 instance.context 与 instance.do_context，得到 z_obs、z_do、二者差值与 direct predicted trajectory。
4. src\evaluate_epicf_icas_transfer.py 将这些表示用于 correction feature、representation shift、PCA information/radius space 与 acquisition descriptors。
5. external\epicf\data_dictionary.csv 明确说明 scenario cases 与 compartment states 是模型生成的 scenario-specific quantities。

因此，代码没有在 acquisition 时读取 anchor 后的 true_delta 标签，但候选描述包含 counterfactual scenario 在 anchor 前的模拟 trajectory/state。

### 7.2 为什么这不是一个已经证明的 label leakage

当前 query label 是 anchor 后 21 步 counterfactual effect trajectory。现有测试验证：

- 修改未查询 pool labels 不改变 first ICAS query；
- county roles 完整互斥；
- selected prefixes 唯一且长度正确。

所以不应把当前实现直接写成“使用了未查询未来标签”或“明显 oracle leakage”。

### 7.3 真正未定义的是可得性与成本

需要明确回答：

- 在候选 query 被选择之前，counterfactual prefix cases 是否免费可得？
- scenario-specific S/E/R/D states 是 benchmark-provided descriptors，还是只有运行 ABM 后才能得到？
- 如果运行整个 counterfactual prefix 本身有成本，为什么只有 anchor 后 21 步 outcome 被计入 query budget？
- 论文所说的 observable representation 是“在 EpiCF 文件中可见”，还是“在真实部署时可观测”？
- 同一 acquisition policy 转移到没有 scenario prefix/state 的系统时，输入接口是什么？

### 7.4 对论文主张的影响

如果这些 prefix/state 在 EpiCF audit protocol 中预先提供，则当前结果可以成立，但范围应写成：

> benchmark-visible candidate descriptors 下的 active audit。

如果预期真实协议在查询前只有 factual history、action metadata 与 frozen-model predictions，则当前 EpiCF acquisition representation 可能比目标部署获得更多信息，需要重新运行 label-free feature contract。

### 7.5 必须补做的契约与测试

P0 文档补强：

- 建立一张 feature provenance table，逐列写明 source、timestamp、cost、query 前是否可得。
- 把 “observable” 拆成 benchmark-visible、deployment-visible 和 label-revealed。
- 在论文中明确 EpiCF candidate 的 counterfactual prefix 是 protocol input 还是 simulation output。

P1 实验补强：

- 增加 factual-only acquisition representation：
  - factual context；
  - intervention action/policy metadata；
  - frozen model 对 edited context 的 prediction；
  - 不使用 scenario-generated pre-anchor outcomes/states。
- 比较原始表示与 factual-only 表示的 N43/N45 rankings。
- 增加单元测试，禁止 acquisition feature builder 访问 declared label-time 之后或 declared unavailable 的列。

### 7.6 决策门槛

- 若 factual-only representation 下主要 discovery-correction ranking 与 support failure 方向保持，外部可迁移解释显著增强。
- 若结论只在 simulator-provided counterfactual prefix/state 下成立，则保留 EpiCF benchmark 结果，但把 “input-only support proxy” 与真实部署可用性进一步降级。

---

## 8. 其他 Major Issues

### 8.1 理论结果有价值，但不是通用不可能性

Proposition 1 是 coordinate-lookup learner 的 existence construction；Proposition 3 是 Lipschitz nearest-neighbor target、bounded label error 与 explicit reference support 下的 bound；prefix-extendibility counterexample 证明 one-step feasibility 不保证 terminal feasibility。

这些结论都正确且有启发性，但共同边界是：

- 没有给出 discovery 与 correction 何时必然对齐或必然冲突的必要充分条件；
- 没有证明所有 hybrid selector 都失败；
- 没有给出可计算且验证成功的 B-extendible policy；
- radius theorem 与 primary gated-ridge reader 不同构。

当前论文已基本承认这些边界。若要提高上限，下一步应是 characterization theorem 或成功的 prospective group-aware policy，而不是继续在 N45 folds 上调 factor。

### 8.2 多指标、多预算、多 reader 的区间不是同时置信区域

项目报告：

- 多个 budgets；
- pooled 与 worst-policy；
- binary、trajectory 与 effect metrics；
- 六种 readers；
- 多个 baselines。

当前每个 cell 的 hierarchical bootstrap interval 是有用的描述，但不等于对整个结果矩阵的 simultaneous 95% guarantee。论文不应把“多个 nominal intervals 排除零”解释成已经完成全家族错误率控制。

整改：

- headline decision 继续依赖预声明 gate，而不是事后挑 interval；
- 对 N48 matrix 增加 max-statistic/bootstrap simultaneous sensitivity，或在 caption 明确 intervals are pointwise；
- 报告 fold-level effect distribution，避免只依赖聚合 CI。

### 8.3 “所有 consequential choices 都 test-separated”目前不可被第三方独立核验

本地 preregistration、stop rule、interruption log 与 claim audit 体现出较好的过程纪律。但当前 Git 状态是：

- HEAD 为 bca3d622086d06a80c9712e246221402b86e9f86，日期 2026-07-10；
- 主论文当前版本已修改但未提交；
- N43/N45/N48 preregistration、raw outputs、validators、summaries 大多未被当前 commit 跟踪；
- outputs\*.json 被 .gitignore 排除；
- 本地文件时间不能替代可信外部时间戳。

因此当前可以说：

> 本地记录显示 reported consequential choices 按测试角色分离。

不能要求外部审稿人仅凭当前仓库相信：

> 所有冻结时间与 outcome inspection 顺序均已经被独立、不可篡改地证明。

### 8.4 发布级复现仍未封装

当前缺少：

- requirements.txt、environment.yml、uv.lock、conda-lock 或容器镜像；
- 单一 canonical reproduction entry point；
- EpiCF 数据自动下载与 checksum；
- 原始 JSON 的版本化 manifest/hash；
- 从原始输出重建 N43/N45/N48 summary、figure 和 paper table 的一键流程；
- 固定 hardware/software versions 的完整导出。

此外：

- N43 launcher 默认 conda env 为 aaai3；
- N45/N48 public mirror 使用 thymic_baseline；
- README.md 仍保留旧项目标题与早期 thesis；
- configs 目录没有覆盖当前 N43/N45/N48 全部冻结配置。

这不推翻现有结果，但会显著影响 artifact review 与审稿人对决策纪律的信任。

### 8.5 负结果的新颖性需要持续防止被简化为 adaptive sampling bias

论文的新意不应押在 ICAS 或 RCAS 是全新的通用算法。更稳健的 novelty package 是：

- 同一昂贵 intervention label budget 的 dual-use constraint；
- unique discovery optimum 的有限分离；
- 强 ENS baseline 下的经验 frontier；
- 两个自然 support hypotheses 的 prospective falsification；
- pooled/worst-policy/trajectory 与 fixed-reader matrix 的联合边界；
- 由 failure 反推 prefix extendibility 与 group-aware design requirement。

审稿风险是读者将结果压缩为“failure-seeking samples are biased”。需要继续突出：

- same-budget cumulative discovery contract；
- 同一 label 同时承担 discovery 和 correction；
- support certificate 被明确冻结并检验；
- learner-aligned 1-NN 的局部成功和高预算反转；
- 论文不是只报告一个采样偏差现象，而是识别证据用途之间的不可替代性。

### 8.6 物理实验不能替代新的 acquisition-ranking domain

物理结果对跨学科叙事有价值，但它验证的是：

> observational fit 不足以决定 intervention fidelity。

它没有验证：

> failure-search selection 与 representative correction selection 在物理系统中保持相同 ranking。

因此 Figure 3 应继续作为 premise/boundary evidence，而不是 external confirmation 计数的一部分。

---

## 9. 可复现性与版本一致性审计

### 9.1 已有优点

- raw server JSON 保留 config、split、seed、selected keys、metrics 与 metadata。
- N43/N45/N48 都有独立 validator。
- N48 validator 对 selected-key replay 做精确字符串级核对。
- figure_cross_domain_audit_failure 由聚合 CSV 自动生成，而非在绘图代码中硬编码 headline 数字。
- 主论文提供具体 thresholds、budgets、fold/model hierarchy 与 decision boundaries。
- 64 项测试覆盖 split、label-independence、prefix、radius、worst-group、readout 与 summary gate。

### 9.2 当前缺口

- 结果没有进入可追溯 Git snapshot。
- 原始输出默认被 .gitignore 忽略。
- 环境名称不一致且没有 lock。
- EpiCF 文件存在于本地，但没有下载/校验脚本。
- 本地 preregistration 缺少不可变外部时间戳。
- README 与当前论文身份不一致。

### 9.3 投稿前最低交付包

1. 冻结一个 release commit/tag，包含：
   - 主论文源码；
   - 所有核心实现与 tests；
   - preregistration 与 decision memos；
   - validator；
   - 聚合 summaries；
   - 不可存储大 JSON 时，至少提供 SHA-256 manifest 与公开 artifact 地址。
2. 提供 environment lock，并记录 Python、PyTorch、CUDA、scikit-learn、NumPy、pandas 与 matplotlib 版本。
3. 提供一键 pipeline：
   - validate raw outputs；
   - summarize N43/N45/N48；
   - regenerate figures/tables；
   - run 64 tests；
   - compile paper/checklist。
4. 为 EpiCF 与 Causal Chambers 建立下载、license、版本与 checksum manifest。
5. 更新 README，使标题、核心主张与当前目录入口一致。

---

## 10. Claim status matrix

| 当前主张 | 审计状态 | 当前安全表述 |
|---|---|---|
| Discovery 与 correction 可以任意分离 | Supported within specified learner | 对 coordinate-lookup learner 存在任意有限加性 gap，且 discovery optimum 唯一 |
| 经验冲突不只是 severity oracle tie 造成 | Supported on controlled protocol | random/diverse/mechanism-stratified failure-only ties 与 ENS 均保留冲突 |
| 结果在五个 forecasters、50 个 pools 上复制 | Supported with hierarchy qualifier | 50 个 model-pool units 嵌套在五个 forecasters 内 |
| ICAS 在受控实验中成功 | Supported for scoped binary gate | N41 通过 binary-risk gate；continuous trajectory result mixed |
| ICAS 零调参转移到 EpiCF | Rejected by registered local gate | discovery gains transfer，但 all-budget correction control 失败 |
| RCAS 在 untouched interacting policies 上保留 discovery | Supported | 对 policy-kcenter 的四个 discovery gains 均为正且区间下界高于零 |
| RCAS 提供 portable all-budget correction certificate | Rejected in evaluated protocol | pooled/worst-policy/trajectory gates 未全部通过 |
| N45 failure 由 support mismatch、imbalance、fallback 导致 | Weak / diagnostic association | failure 与三项 diagnostics 同时出现，未完成因果识别 |
| N48 独立确认 N45 | Not established | N48 是同 selections、同 test folds 的 post-confirmation fixed-selection sensitivity |
| N48 排除 gated-ridge-only artifact | Supported within same test domain | 五种 readouts 满足预声明 conflict rule；radius 1-NN 体现 learner dependence |
| EpiCF 是第二个独立 external domain | Not established | single/multi 是同 EpiCF county partition 下的两类 policy settings |
| EpiCF acquisition 只用部署时免费可见信息 | Not assessable without feature contract | 未读 anchor 后标签，但使用 benchmark-provided counterfactual prefix/state |
| 五个 folds 等于 15 个独立外部复制 | Unsupported | 顶层推断单元为五个 folds，model seeds 位于 fold 内 |
| 物理系统复制 active-policy ranking | Unsupported | 物理实验只支持 forecast-intervention premise |
| 两个 support constraints 的失败证明所有 hybrids 都失败 | Unsupported | 只证明两个自然 proxy 在 evaluated protocols 中未提供 all-budget control |
| 当前仓库可被第三方一键复现 | Not yet established | 核心文件与结果存在，但缺 commit snapshot、environment lock 与 data checksum pipeline |

---

## 11. 优先整改计划

### P0：投稿前必须完成

1. **冻结可验证快照**
   - commit/tag 当前论文、代码、tests、validators、summaries 与 decision memos；
   - 对被忽略的大 JSON 生成 hash manifest。
2. **补齐 feature availability contract**
   - 对 EpiCF 每类 feature 标明 source、time、cost、query 前可得性；
   - 明确 counterfactual prefix/state 的协议身份。
3. **统一证据身份**
   - N45：policy-shift confirmation，而非独立新域；
   - N48：post-confirmation fixed-selection sensitivity，而非重新确认；
   - physical：premise evidence，而非 acquisition ranking。
4. **固化复现环境**
   - environment lock；
   - 统一 conda env 名称；
   - 数据下载/checksum；
   - 一键 validate/summarize/figure/test/compile。
5. **保持统计措辞**
   - five top-level folds；
   - 逐 cell intervals 不称为 simultaneous guarantee；
   - 50 pools 不称为 50 independent models。

### P1：提升到更强 AAAI / general-ML 稿件

1. 用 factual-only、deployment-available EpiCF representation 重跑关键 rankings。
2. 报告 N45 五个 fold-level effects 与 leave-one-fold-out stability。
3. 对 N48 reader × budget matrix 做 simultaneous sensitivity。
4. 在新的 acquisition-ranking domain 完成真正独立验证。
5. 发展 group-aware、prefix-extendible policy，并在 unused data 上前瞻测试。
6. 给出 discovery-correction alignment/divergence 的更一般理论条件。

### P2：展示与 artifact 完成度

1. 更新 README 与项目标题。
2. 为 N43/N45/N48 建立 canonical config files。
3. 将 figure/table generation 全部接到 raw-output manifest。
4. 在 artifact 文档中加入硬件、运行时、预计成本与失败恢复说明。
5. 保留当前 PDF 的版式质量；仅对第 5 页高密度术语做轻量可读性优化。

---

## 12. Go / Pivot / Stop 决策门槛

### Go：按当前主线提交 AAAI

同时满足：

- 64 项测试与四个正式输出 validator 继续通过；
- N43/N45/N48 数值由冻结 raw outputs 可自动重建；
- feature availability contract 说明 counterfactual prefix/state 的合法协议身份；
- 论文继续把 five folds、policy shift、N48 sensitivity 与 physical premise 分开；
- release snapshot、environment lock 与 checksum manifest 完成；
- 不新增 universal impossibility、independent-domain 或 learner-general 强主张。

此时可保留当前核心定位：

> Finding failures is not fixing them：同一 intervention-label budget 下，failure discovery、representative evaluation 与 downstream correction 是不同证据用途。

### Pivot：保留科学结论，收缩外部可部署解释

若 factual-only representation 下 N43/N45 ranking 明显变化，或 counterfactual prefix/state 不能被合理视为 query 前可得，则：

- 把 EpiCF 结果明确限定为 benchmark-visible scenario descriptors；
- 删除 “portable input-only support” 的暗示；
- 把核心重心放回：
  - finite separation；
  - FI-Bench strong-search frontier；
  - EpiCF protocol-boundary audit；
  - support proxy 对 feature contract 的依赖。

这仍然可以形成一篇有价值的审计方法/负结果论文，但外部迁移主张需要降级。

### Stop：停止当前“外部 transfer failure”强主线

仅在以下组合同时出现时停止：

- deployment-available feature rerun 不再显示 EpiCF discovery-correction conflict；
- fold-level 结果显示 headline 由单一 fold 驱动；
- raw-output regeneration 不能复现论文 N43/N45/N48 数值；
- selected-key replay 或 split integrity 出现失败。

即便如此，也不必放弃整个项目；可保留有限分离、受控 ENS frontier 与物理 premise，重写为较窄的 evidence-utility paper。

---

## 13. Review setup

- **Input scope：** 完整 8 页主论文、理论说明、核心代码、64 项测试、N43/N45/N48 正式输出与聚合结果、复现材料。
- **Assessment boundary：** 未重新训练全部 GPU 模型，未进行全新第三方端到端复现，未进行新的全网 prior-art 检索。
- **Shared manuscript claim summary：** 同一昂贵干预标签预算被同时用于 failure discovery 与 held-out correction 时，两个效用可以理论分离并在受控/策略场景中经验冲突；两个自然 support certificates 未提供外部 all-budget correction control。
- **Visible evidence base：** 指定学习器下的唯一最优有限构造；五 forecasters/50 nested pools；ENS；N41；五 EpiCF folds × 三 model seeds；N43/N45 冻结 gates；N48 六 reader 固定选择重放；两次 physical walk checks。
- **Missing materials affecting confidence：** 独立 acquisition-ranking domain；deployment-available feature rerun；发布级 Git/environment/data snapshot；更一般理论 characterization。

---

## 14. Reviewer 1：技术正确性侧重

- **Overall assessment：** 当前 scoped case 技术上可信，没有发现核心代码-结果-论文矛盾。输出完整性、selected-key replay、split disjointness 与 learner sensitivity 均有明确验证。主要限制来自五个顶层 folds、同一 EpiCF 生态的复用和 feature availability contract。
- **Who would be interested, and why：** active search、model auditing、causal acquisition、adaptive evaluation 与 audit-to-repair 研究者会关心，因为论文展示了发现错误的高收益集合不自动成为支持 held-out correction 的好数据。
- **Major strengths：**
  - unique discovery optimum 排除纯 tie-breaking 反驳；
  - ENS 排除弱搜索反驳；
  - pooled、worst-policy 与 trajectory metrics 同时报告；
  - N48 精确重放 N45 selections；
  - 失败 gates 被保留而非调参掩盖。
- **Major concerns：**
  - 顶层 EpiCF cluster 只有五个；
  - N43/N45 共享 county partitions；
  - N48 是同 test-domain sensitivity；
  - counterfactual prefix/state 的查询前可得性未完全定义；
  - 逐 cell interval 不是 simultaneous region。
- **Technical failings to address before the case is established：**
  - 冻结 release snapshot；
  - 明确 feature provenance/timing/cost；
  - 保留所有 learner/domain/statistical scope qualifiers；
  - 不把本地 preregistration 说成外部不可变证明。
- **Nature-style criteria：**
  - originality：中等偏强，集中在 dual-use intervention-label contract 与 falsification program；
  - scientific importance：对 adaptive auditing 有明确意义；
  - interdisciplinary readership：中等，主要覆盖 AI evaluation、active learning 与 causal ML；
  - technical soundness：在当前范围内较好；
  - readability：总体良好，第 5 页信息密度偏高。
- **Recommendation posture：** AAAI borderline positive / weak accept，条件是完成 P0 并维持 scoped claims。

---

## 15. Reviewer 2：原创性与科学意义侧重

- **Overall assessment：** 论文最有价值的贡献不是一个成功新 selector，而是把 failure discovery、population evaluation 与 downstream correction 作为三类不可互换的证据，并用理论构造和连续失败检验建立该原则。
- **Who would be interested, and why：** 建立 red-team datasets、收集昂贵 causal labels、做 active testing 或将 audit labels 用于 repair 的研究者和部署团队会关心，因为这直接影响预算如何分配以及结果如何报告。
- **Major strengths：**
  - 标题与主张反直觉且易记；
  - closest-work 边界相对诚实；
  - negative results 被组织成 hypothesis tests，而非失败实验堆积；
  - radius 1-NN 的局部成功使论文避免夸大 learner-independent failure；
  - prefix extendibility 提供了面向后续算法的设计条件。
- **Major concerns：**
  - 审稿人可能把结论简化为已知 adaptive sampling bias；
  - 两个 support families 不是完整 taxonomy；
  - 缺少成功算法和独立新域限制了上限；
  - physical evidence 扩展的是 premise，不是核心 ranking。
- **Technical failings to address before the case is established：**
  - 强调 same-label、same-budget、immediate discovery + downstream reuse 的独特协议；
  - 不把 ICAS/RCAS 包装成 retained algorithmic contribution；
  - 不把 policy shift 写成 cross-domain replication；
  - 用 release snapshot 支撑“决策纪律”本身。
- **Nature-style criteria：**
  - originality：问题形式与证据程序较强，算法原创性中等；
  - scientific importance：对 AI auditing 社区较强；
  - interdisciplinary readership：潜力中等，需更少术语化地解释 evidence reuse；
  - technical soundness：良好但受外推边界限制；
  - readability：主线清楚。
- **Recommendation posture：** weak accept for AAAI；若要更高 ceiling，需要新理论或 genuinely fresh acquisition-ranking domain。

---

## 16. Reviewer 3：跨领域可读性与完成度侧重

- **Overall assessment：** 论文已经形成完整线性叙事：先建立 forecast-intervention gap，再定义 dual utility，给出 separation，验证 strong search，检验并拒绝两种 support remedy，最后用 reader sensitivity 与 physical boundary 收束。
- **Who would be interested, and why：** evaluation practitioners、deployment teams 与数据治理人员会关心“一个 audit score 不能同时代表 discovery、prevalence 和 repair usefulness”的操作建议。
- **Major strengths：**
  - 标题、摘要和结论一致；
  - Figure 2 将三个 evidence stages、六 readers 与 policy drift 集中展示；
  - Figure 3 清楚标注不代表 individual counterfactual；
  - limitations 对 learner、fold、domain 与 physical boundary 坦诚；
  - PDF 版式完整，无可见渲染问题。
- **Major concerns：**
  - 第 5 页需要同时理解 policy codes、risk gates、readouts 与 intervals；
  - “observable”“support”“certificate”“correction”对非专门读者仍可能过密；
  - README 与最终论文身份不一致会削弱 artifact 第一印象；
  - 复现入口与环境锁尚未达到论文展示的成熟度。
- **Technical failings to address before the case is established：**
  - 增加简短 feature provenance schematic/table；
  - caption 明确 pointwise intervals 与 evidence identity；
  - 更新 README 和 reproduction entry point；
  - 不需要为了可读性新增实验，但必须让证据层级一眼可见。
- **Nature-style criteria：**
  - originality：中等偏强；
  - scientific importance：对目标社区强；
  - interdisciplinary readership：中等；
  - technical soundness：在限定范围内良好；
  - readability：高于多数高密度 ML 稿件，但 artifact 文档落后于正文。
- **Recommendation posture：** weak accept for AAAI，完成 P0 后可提交。

---

## 17. Cross-review synthesis

- **Consensus strengths：**
  - 主张反直觉、清楚且与实际 audit budget 决策相关；
  - 指定学习器下的唯一最优 separation 是有效理论锚点；
  - ENS、五 forecasters/50 nested pools 与多指标外部实验构成较完整反驳链；
  - N43/N45 失败被按冻结 gate 保留；
  - N48 精确 selected-key replay 提供了可信的 learner sensitivity；
  - 论文对 physical evidence 和 learner dependence 的边界较诚实。
- **Consensus technical risks：**
  - 五个顶层 EpiCF folds；
  - N43/N45 共享 county partition，只是 policy shift；
  - N48 不是 fresh confirmation；
  - feature availability/timing contract 未闭合；
  - Git/environment/data snapshot 不完整；
  - 理论与经验都不支持 universal impossibility。
- **Where emphasis differs：**
  - Reviewer 1 最关注推断层级、feature contract 与复现；
  - Reviewer 2 最关注负结果能否与常识性 sampling bias 拉开距离；
  - Reviewer 3 最关注证据身份能否被非专门读者快速理解，以及 artifact 是否与正文同等成熟。
- **Broad-interest / significance readout：** 对 AAAI 的 AI evaluation、active learning、causal ML 与 time-series auditing 交叉读者具有足够意义；尚未达到通用理论或通用算法的最高上限。
- **Most important issues before a stronger case：**
  1. deployment-available representation 验证；
  2. genuinely independent acquisition-ranking domain；
  3. characterization theorem 或成功的 prefix-extendible group-aware policy；
  4. release-grade immutable artifact。

---

## 18. Risk / unsupported claims

在新增证据前，不应写成既定事实的主张包括：

- discovery-correction conflict 对所有 correction learners 都成立；
- 两个 support constraints 的失败证明任何 hybrid selector 都不可能成功；
- N43 与 N45 是两个相互独立 external domains；
- 15 个 fold-model units 是 15 次独立外部复制；
- N48 提供了新的 independent confirmation；
- five of six readers 等于 five independent confirmations；
- N45 diagnostics 已经因果识别 support misspecification、policy imbalance 与 fallback；
- EpiCF 中所有 counterfactual prefix/state 在真实部署时都免费可观测；
- physical wind-tunnel study 复制了 active-policy ranking；
- 当前 local preregistration 顺序已被不可篡改外部记录证明；
- 当前仓库已经可以从干净环境一键重建全部 headline results；
- Proposition 1 是 learner-independent impossibility theorem；
- current intervals 对全部预算、指标和 readers 提供 simultaneous 95% coverage。

这些表述多数属于“可能在未来得到支持，但当前证据层级不足”，并不等于本次审计已经证明它们必然为假。

---

## 19. 最终项目主理人判断

AAAI_3 当前最正确的管理方式是：**不再开发第三个 selector，也不再在 N45/N48 folds 上扩展 post-hoc 方法空间；先完成 feature contract 与 release snapshot，然后按 scoped negative-result paper 提交。**

理由是：

1. 核心现象已经通过理论构造、neutral ties、strong ENS、nested replication、两类 EpiCF policy settings 与六 reader sensitivity 得到充分的范围内支持。
2. 继续在同一 EpiCF folds 上增加算法或 reader 的边际价值很低，反而增加 researcher-degree-of-freedom 风险。
3. 当前真正可能改变论文可信度的不是更多数值，而是：
   - query 前到底能看到哪些特征；
   - 结果与决策记录能否由第三方从冻结快照复核；
   - 是否严格区分 policy shift、post-confirmation sensitivity 与 independent domain。
4. 若 P0 完成，这篇论文的当前证据强度足以支持 AAAI weak-accept 级别评价。
5. 若未来希望显著抬高上限，必须投入到新域、可部署表示、更一般理论或成功的 prospective policy；不能用更多同-fold 分析制造“独立证据”的错觉。

最终结论：

> **当前核心结果成立；主要风险是外推与复现身份，而不是已经发现的致命技术错误。可按 AAAI 主线继续，但必须以 five-fold、same-EpiCF policy shift、N48 fixed-selection sensitivity 和 explicit feature contract 为硬边界。**

---

## 20. 本次复核记录

### 20.1 测试

执行：python -m pytest -q  
结果：64 passed。

### 20.2 正式输出验证

- N43 validator：
  - files = 15
  - split_model_units = 15
  - test_counties = 120
  - records = 1800
  - status = valid
- N45 single validator：
  - files = 15
  - records = 720
  - test_counties = 120
  - status = valid
- N45 multi validator：
  - files = 15
  - records = 1080
  - test_counties = 120
  - status = valid
- N48 replay validator：
  - files = 15
  - records = 1440
  - selected_key_sequences_replayed = 240
  - test_counties = 120
  - status = valid

### 20.3 PDF

- Pages：8
- Page size：letter
- 全页 PNG 渲染检查：通过
- 未见裁切、重叠、不可读字体、缺图、空白页或 unresolved citation。

### 20.4 Git

- HEAD：bca3d622086d06a80c9712e246221402b86e9f86
- Commit date：2026-07-10
- Current branch：main
- 当前论文已修改；大多数 N43/N45/N48 artifacts 尚未进入该 commit。
