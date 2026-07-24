# AAAI-27 严格投稿规范与提交前检查手册

> 适用范围：AAAI-27 Main Technical Track，常规论文，LaTeX 投稿。
>
> 整理日期：2026-07-24。
>
> 本文区分三类要求：
>
> - **[投稿硬性]**：违反后可能无法提交、被删除、被 summary rejected，或失去送审资格。
> - **[格式硬性]**：Author Kit 明确要求；可能导致文件退回修改、出版拒收，严重时影响审稿。
> - **[评审关键]**：不一定构成形式违规，但会直接影响论文评分或 Phase 1 去留。

## 1. 官方依据与适用优先级

### 1.1 官方来源

1. AAAI-27 Submission Instructions
   https://aaai.org/conference/aaai/aaai-27/submission-instructions/
2. AAAI-27 Main Technical Track Call
   https://aaai.org/conference/aaai/aaai-27/main-technical-track-call/
3. AAAI-27 Conference Page
   https://aaai.org/conference/aaai/aaai-27/
4. AAAI-27 Author Kit
   本地文件：`aaai2027/AnonymousSubmission2027.tex`
5. AAAI-27 Reproducibility Checklist
   本地文件：`aaai2027/ReproducibilityChecklist.tex`

### 1.2 发生冲突时的优先级

1. AAAI-27 Main Track 当年网页中的 track-specific 规定。
2. AAAI-27 Submission Instructions。
3. AAAI-27 Author Kit 的匿名投稿部分。
4. Author Kit 的通用 camera-ready 规定。
5. 往年 AAAI 规定只能作为参考，不能覆盖 AAAI-27 当年网页。

特别注意：AAAI-27 Submission Instructions 中的 Paper Modification
Guidelines 链接目前可能跳转到 AAAI-26 页面。除 AAAI-27 页面已经明确重申
的内容外，不应把该旧页面的具体日期或流程自动当成 AAAI-27 规定。

## 2. AAAI-27 关键日期

所有截止时间均为 **Anywhere on Earth，UTC-12，23:59**。

| 事项 | 官方日期 |
|---|---:|
| OpenReview 作者注册开放 | 2026-06-17 |
| OpenReview 论文提交开放 | 2026-06-30 |
| 摘要截止 | 2026-07-21 |
| 正文 PDF 截止 | 2026-07-28 |
| Supplementary material 与 code 截止 | 2026-07-31 |
| Phase 1 rejection 通知 | 2026-09-24 |
| Author feedback | 2026-10-19 至 2026-10-25 |
| 最终录用结果 | 2026-11-30 |
| Camera-ready | 2026-12-14 |
| AAAI-27 会议 | 2027-02-16 至 2027-02-23 |

### 2.1 截止时间规则

- **[投稿硬性]** 只接受 OpenReview 提交，不接受邮件或其他方式。
- **[投稿硬性]** 系统会按截止时间关闭，官方明确说明不提供个人例外。
- 提交后系统不会自动发送确认邮件。需要自行打开 paper ID，使用页面顶部
  `Email` 功能向自己或全体作者发送提交确认。
- Supplementary/code 比正文晚三天，但不能在这三天里修改正文 PDF。

## 3. 作者注册、作者名单与提交数量

### 3.1 OpenReview 账户

- **[投稿硬性]** 所有作者必须完成 AAAI-27 OpenReview 作者注册。
- 同一作者在所有投稿与审稿任务中必须使用同一个 OpenReview 账户和邮箱。
- AAAI-27 预期所有合格作者加入 reviewer pool；只有特殊情况可以例外。
- OpenReview profile、单位、邮箱、论文经历应提前完善，避免资格审查问题。

### 3.2 作者数量限制

- **[投稿硬性]** 每位作者在 AAAI-27 technical track 合计最多 10 篇投稿。
- 该上限不计 AI Alignment 和 AI for Social Impact 特殊 track。
- 不应使用不同邮箱或重复 OpenReview 账户规避限制。

### 3.3 作者名单与顺序

- **[投稿硬性]** 所有修改只允许在 full-paper deadline 前完成。
- 官方明确说明：提交后不得再添加作者。
- 在正文截止前完成作者名单、作者顺序、通信作者和利益冲突检查。
- 摘要截止后不要对标题和摘要做实质性改写。
- Program Chairs 保留对“摘要与最终稿发生实质变化”的论文不经评审直接拒绝
  的权利。

## 4. 摘要注册阶段

### 4.1 标题和摘要必须真实完整

- **[投稿硬性]** 摘要注册时必须填写完整论文标题和完整摘要。
- `test`、`xyz`、空标题、空摘要或其他 placeholder 会被删除。
- 被删除的 placeholder submission 不允许继续提交 full paper。
- 摘要必须真实描述最终提交的研究，不能把 abstract registration 当作占位。

### 4.2 标题规范

- 标题使用 Chicago 风格的 **Title Case**，不能使用 sentence case。
- 动词、名词、代词、形容词、副词通常首字母大写。
- 冠词、并列连词和一般介词通常小写，除非位于标题开头或冒号之后。
- 最终 OpenReview 标题、PDF 标题和 LaTeX `\title{}` 必须一致。

## 5. 页数和正文边界

### 5.1 主 PDF 页数

- **[投稿硬性]** 主 PDF 最多 9 页。
- **[投稿硬性]** 非参考文献内容最多 7 页。
- **[投稿硬性]** 第 8–9 页只能出现 references。
- 不能在第 8–9 页放正文、结论、伦理声明、致谢、脚注、图、表、算法或附录。
- AAAI 并不要求所有论文的 references 必须从第 8 页开始；短于 7 页的论文可以
  更早开始 references。但如果正文用满 7 页，第 8 页第一项必须是
  `References`。
- 参考文献之后不得再出现图、表、附录或正文。

### 5.2 哪些内容计入 7 页

以下全部计入 7 页非参考文献内容：

- Abstract。
- Introduction、Related Work、Method、Experiments、Discussion、Conclusion。
- 主 PDF 内的 content appendix。
- Ethical Statement。
- 所有图、表、算法、脚注和 caption。

### 5.3 Supplementary 不能替代正文

- Reviewers **没有义务**阅读 supplementary material。
- 对论文成立、创新性、核心理论或主要实验结论必不可少的内容必须放在正文。
- 可以单独提交三类材料：
  - Technical supplement。
  - Multimedia archive。
  - Code and data archive。
- Supplementary deadline 是正文 deadline 后三天。
- 不要把关键假设、主定理、核心对比或主要失败结果只放在附录，并在正文中
  要求审稿人自行寻找。

## 6. 匿名与双盲要求

### 6.1 主文匿名

- **[投稿硬性]** 使用：

```latex
\documentclass[letterpaper]{article}
\usepackage[submission]{aaai2027}
```

- 作者位置只写 `Anonymous Submission`。
- 不包含作者姓名、单位、地址、邮箱、ORCID、个人主页或实验室名称。
- 不包含 acknowledgements。
- `submission` 模式应自动隐藏第一页 copyright footer。
- 匿名审稿阶段不需要 copyright transfer form。

### 6.2 自引

- 可以引用自己的既往工作，但必须像引用第三方一样陈述。
- 避免 “our previous work” 或能直接推断作者身份的表达。
- 当完整引文会直接泄露身份时，应按 Author Kit 做匿名化处理。
- 不能通过删掉关键相关工作来达到匿名；匿名化后仍应保证审稿人能判断关系。

### 6.3 PDF 元数据

- **[投稿硬性]** 提交前清除 PDF Author、Creator 中的个人信息及自定义元数据。
- `\pdfinfo` 只保留模板要求的：

```latex
\pdfinfo{
/TemplateVersion (2027.1)
}
```

- 不要在 `\pdfinfo` 中添加 `/Title` 和 `/Author`。
- 检查 PDF properties、embedded files、comments、annotations 和 bookmarks。
- 文件名也不要包含作者姓名、实验室名或单位缩写。

### 6.4 Supplement、代码和链接匿名

- Supplementary PDF、代码压缩包、README、路径、日志、Git remote、commit
  author、模型 checkpoint 路径和图片 metadata 都可能泄露身份。
- 代码仓库若公开，应使用符合当年双盲要求的匿名仓库或匿名镜像。
- Abstract 后可使用官方 `links` 环境提供 Code/Datasets/Extended Version，
  但链接不能去匿名化。
- 不使用 `hyperref` 生成可点击链接；官方 `links` 环境按模板处理。

## 7. PDF 与版面硬性规范

### 7.1 页面和栏宽

- 使用 US Letter：8.5 × 11 inches。
- 必须为 AAAI 双栏。
- 每栏约 3.3 inches。
- 两栏 gutter 为 0.375 inch。
- 首页上边距 1.25 inches。
- 其他页上边距 0.75 inch。
- 左右边距均为 0.75 inch。
- 下边距 1.25 inches。
- 不要用 `geometry` 或手工修改 page size、margin、column width。

### 7.2 PDF 技术要求

- **[格式硬性]** 使用 PDFLaTeX 编译。
- PDF 必须是高分辨率、可正常打开的文件。
- PDF version 至少为 1.5。
- PDF 不得加密或设置密码。
- PDF 不得含页码、页眉、页脚。
- PDF 不得含 embedded hyperlinks 或 bookmarks。
- PDF 与提交源码必须严格一致。
- 所有内容必须位于正文、栏宽和 gutter 边界内。
- LaTeX log 中不能有 overfull box。

### 7.3 字体

- 正文使用 `aaai2027.sty` 自动加载的 Times-like `newtxtext`。
- 正文默认 10pt，12pt leading。
- 不得改变正文字号或行距。
- 数学环境在必要时可缩小，但不得低于 6.5pt。
- 所有字体必须 embedded。
- 只接受 Type 1、TrueType 或 OpenType。
- **[格式硬性]** 任何 Type 3 字体，包括图片中的 Type 3，都不可接受。
- 不要加载 `times`、`helvet`、`courier`、`lmodern` 或其他文本字体包。
- 数学符号可以使用当前发行版提供的 Type 1 Computer Modern。

### 7.4 非拉丁字符

- Author Kit 明确限制正文中的非 Roman 字体。
- 中文、日文、韩文、阿拉伯文、希伯来文、泰文、俄文等字符不得依赖
  CID/Identity-H 字体直接进入正文 PDF。
- 必须使用时，应放入位图图像，或在外部将字体转换为 outlines。
- 检查图中字体是否仍以 CID/Identity-H 方式嵌入。

## 8. LaTeX 前导区

### 8.1 匿名投稿建议严格保持官方顺序

```latex
\documentclass[letterpaper]{article} % DO NOT CHANGE THIS
\usepackage[submission]{aaai2027}    % DO NOT CHANGE THIS
\usepackage[hyphens]{url}            % DO NOT CHANGE THIS
\usepackage{graphicx}                % DO NOT CHANGE THIS
\urlstyle{rm}                        % DO NOT CHANGE THIS
\def\UrlFont{\rm}                    % DO NOT CHANGE THIS
\usepackage{natbib}                  % NO OPTIONS
\usepackage{caption}                 % NO OPTIONS
\frenchspacing                      % DO NOT CHANGE THIS
\pdfinfo{
/TemplateVersion (2027.1)
}
```

可以按论文需要加载标准数学、表格和算法包，但不得覆盖 AAAI 样式。

### 8.2 明确禁止的 package

Author Kit 列出的禁用 package 包括：

```text
authblk
babel
balance
cjk
epsf
epsfig
euler
float
fullpage
geometry
graphics
hyperref
layout
lmodern
navigator
pdfcomment
pgfplots
psfig
pstricks
t1enc
times
titlesec
tocbibind
ulem
```

补充说明：

- 使用 `graphicx`，不要使用 `graphics`。
- 论文源码不得直接加载 `pgfplots`；应在外部生成 PDF 图。
- `algorithm`/`algorithmic` 是官方示例允许的算法环境。不要自行额外加载
  `float` package 或用 `[H]` 强制固定位置。
- 任何会改变 float spacing、margin、font、line spacing、caption 或
  bibliography presentation 的 package，即使未出现在上述列表，也应视为禁止。

### 8.3 明确禁止或高风险的命令

Author Kit 列出的禁用命令包括：

```text
\abovecaption
\abovedisplay
\addevensidemargin
\addsidemargin
\addtolength
\baselinestretch
\belowcaption
\belowdisplay
\break
\clearpage
\clip
\columnsep
\float
\linespread
\newpage
\pagebreak
\setlength
\textheight
\tiny
\topmargin
\trim
\vskip{-
\vspace{-
```

注意：

- `\setlength{\tabcolsep}{...}` 是 Author Kit 为压缩表格列间距明确允许的例外。
- 不要修改 `\textwidth`、`\textheight`、`\columnsep`、`\topmargin`、
  `\oddsidemargin`、`\evensidemargin`、`\parskip` 或 `\parindent`。
- 不要修改 caption、figure、table、section 和 reference 周围的间距。
- 不要使用负 `\vspace` 或负 `\vskip` 挤页面。
- 不要使用 `\clearpage`、`\newpage` 或 `\pagebreak` 强制 references 起页。
- References 应通过真实内容长度和正常 float 排布自然衔接。
- 不要直接修改 `aaai2027.sty`。

## 9. 正文、标题和章节

### 9.1 正文

- 正文必须为黑色 10pt Times-like Roman，12pt leading。
- 正文不能使用彩色文字。
- 不得缩小正文字号或压缩行距。
- 新段落通常缩进 10pt；紧跟标题的第一段不缩进，由模板自动完成。
- 长引文左右各缩进 10pt，并正确标明来源。
- Footnote 应谨慎使用、连续编号，并置于页底。

### 9.2 Abstract

- 使用官方 `abstract` 环境。
- 不要额外缩进 abstract。
- **Abstract 中不得引用文献。**
- Abstract 必须与 OpenReview 中提交的摘要实质一致。
- 不应在 abstract 中放公式编号、脚注、链接或未经正文支持的强 claim。

### 9.3 Section

- 不得修改 heading 字号、字体和上下间距。
- Section numbering 可选。
- `secnumdepth` 只能设为 0、1 或 2，不能编号 subsubsection。
- 不要过度切分标题，使论文看起来像提纲。

### 9.4 章节顺序

Author Kit 要求以下顺序：

1. Main content。
2. Content appendix，如有，且计入正文页数。
3. Ethical Statement，如有，必须不编号。
4. Acknowledgments，如有，只用于 camera-ready；匿名审稿版必须删除。
5. References，不编号，且位于论文最后。
6. 单独 supplementary/technical appendix，仅在 track 允许时提交。

## 10. 图的严格规范

### 10.1 文件格式和生成方式

- 只使用 `.jpg`、`.png` 或 `.pdf`。
- 禁止 `.gif`、`.ps` 和 `.eps`。
- 位图在最终排版尺寸下应至少 300 dpi。
- 优先使用真正的矢量 PDF。
- `pgfplots` 不得出现在主论文源码中。
- 使用 pgfplots/TikZ 制图时，应在外部单独编译，生成裁剪后的 PDF，再通过
  `\includegraphics` 插入。

### 10.2 裁剪和缩放

- 图片必须在 LaTeX 外部完成真实裁剪。
- 禁止 `trim`、`clip`、`viewport` 或只修改 bounding box 的假裁剪。
- PDF media box 应在插入前就正确。
- 图应在外部调整到合适物理尺寸，不要依赖 LaTeX 对整张图大幅缩放。
- 不得因整体缩放使图中文字低于 9pt。

### 10.3 位置

- 图应出现在正文首次讨论它的当页或下一页。
- 不得把所有图集中放在论文末尾。
- 图优先置于页面顶部，其次底部。
- 跨双栏的图使用 `figure*`。
- 不得侵入边距或 gutter。
- 不得使用 `minipage` 组合多子图。

### 10.4 图中文字和 caption

- 图内所有 labels、ticks、legend 和 annotation 至少 9pt。
- 推荐使用 Times Roman 或 Helvetica。
- Figure caption 必须放在图下方。
- Caption 必须为 10pt Roman。
- Caption 不能整体加粗或斜体。
- Figure number 应连续编号。
- 每张图必须在正文中通过 `Figure~\ref{...}` 明确引用。
- 正文必须说明图回答了什么问题，而不是仅写 “Figure 2 shows results”。

### 10.5 颜色、灰度和可访问性

- 颜色只应用于图和少量必要细节，不用于正文句子。
- Author Kit 要求 WCAG 2.0 对比度大于 4.5:1。
- 图必须在灰度打印下仍可解读。
- 不得仅用红/绿、蓝/紫等颜色区分类别。
- 同时使用 marker、线型、明度、hatch 或直接标签。
- 对色觉障碍读者也应可区分。
- 提交前必须生成灰度版本逐图检查。

### 10.6 线条和绘图

- 所有实际绘制 stroke 至少 0.5pt。
- 推荐线宽在 0.5–2pt。
- 禁止 hairline 或 0pt line。
- 避免文字压在线、marker、阴影或误差条上。
- 阴影若使用，Author Kit 建议约 133 lines/inch。
- 图例和 annotation 不得遮挡数据点。

### 10.7 照片和图像

- 照片建议直接使用 grayscale。
- 不要 prescreen。
- 在最终排版尺寸下至少 300 dpi。
- 不要假设彩色照片转灰度后仍有相同可读性。

## 11. 表格的严格规范

- Table caption 必须放在表格**下方**，不能放在上方。
- Caption 为 10pt Roman，不能整体加粗或斜体。
- 表格主体默认 10pt，必要时可以使用 9pt。
- 不得低于 9pt。
- 禁止用 `\resizebox`、`\scalebox` 等整体缩放表格。
- 可以通过以下方式合理压缩：
  - 减少小数位。
  - 缩短列名。
  - 调整内容表达。
  - 使用允许的 `\setlength{\tabcolsep}{...}`。
- 单栏放不下时使用 `table*` 跨双栏。
- 双栏仍放不下时必须拆表，不能继续缩小字号或越界。
- 表格不得侵入 gutter 或 margin。
- 每张表必须在正文明确引用，并解释重点行、比较对象和结论。
- 加粗必须有语义，例如最佳主结果、预注册 operating point 或关键对照；不能
  为视觉效果随意加粗。

## 12. Algorithm 和代码 Listing

### 12.1 Algorithm

- Algorithm 是特殊 illustration。
- 优先置于页面顶部或底部。
- Caption 位于算法顶部的 header 区域。
- Caption 左对齐，并由水平线包围。
- 算法主体结束处应有水平线。
- 可自行决定是否显示行号。
- 可使用官方示例中的 `algorithm` 和 `algorithmic`。
- 不要用 `[H]` 或额外 `float` package 强制固定。

### 12.2 Listing

- Listing 优先置于页面顶部或底部。
- Caption 位于 listing 顶部 header。
- Caption 左对齐，并由水平线包围。
- Listing 末尾使用水平线。
- 不使用背景色。
- 行号必须位于栏宽以内。

## 13. 参考文献和引用

### 13.1 References 位置

- References 必须位于论文最后。
- 第 8–9 页只能是 references。
- References 之后不能再出现 figure、table、appendix 或 supplementary。
- 不要用人工 page break 命令推 references。

### 13.2 字号和样式

- 使用 `aaai2027.bst`。
- `aaai2027.sty` 已设置 bibliography style，不要再写
  `\bibliographystyle{...}`。
- References 默认可与正文同字号。
- 只有 references 可以在需要时缩到 `\small`，即 9pt/10pt leading。
- 不得小于 9pt。
- 使用 `natbib`，不要给 `natbib` 添加 options。
- 不使用 `hyperref` 或 `navigator`，否则参考文献可能损坏。

### 13.3 文献质量

- 引用与论文最相关的已发表同行评审工作。
- 即使某项工作只在 arXiv，若在领域内广为人知，也可能影响审稿人对 novelty
  的判断。
- 在 full-paper deadline 前两个月内发表的论文被视为 contemporaneous，
  作者没有强制义务处理，但 camera-ready 阶段建议补充。
- 每条引用必须真实存在。
- 作者、题目、会议/期刊、年份、页码和 DOI/arXiv ID 应准确。
- 不存在的 AI 生成文献属于严重科研诚信问题。
- 不应使用 citation padding，也不应漏掉最直接竞争工作。
- Abstract 中不能出现 citation。

## 14. Reproducibility Checklist

### 14.1 提交形式

- **[投稿硬性]** 必须完成 AAAI-27 Reproducibility Checklist。
- Checklist 必须作为独立文件上传到 OpenReview 指定字段。
- 不应合并到 7 页正文中。
- Reviewers 可以看到 checklist，其内容会影响可复现性评价和最终决定。
- 只替换模板中的 `Type your response here`。
- 只能使用每题允许的 `yes`、`partial`、`no` 或 `NA`。
- 不要修改 question 文本、命令或 checklist 结构。

### 14.2 Checklist 覆盖内容

一般结构：

- 是否给出新 AI 方法的概念框架或 pseudocode。
- 是否区分客观结果、观点、假设和 speculation。
- 是否提供帮助复现所需的背景文献。

理论贡献：

- 是否包含理论贡献。
- 假设和限制是否正式、清晰。
- 新 claim 是否用 theorem/proposition 等正式表达。
- 是否包含完整证明。
- 复杂结果是否给出 proof sketch 或 intuition。
- 是否引用所使用的理论工具。
- 理论 claim 是否有适当的实证验证。
- 用于排除或证伪 claim 的实验代码是否提供。

数据集：

- 为什么选择这些数据集。
- 新数据集是否在 data appendix 中提供。
- 新数据集是否计划以研究可用许可证公开。
- 既有数据集是否正确引用。
- 既有数据集是否公开。
- 非公开数据是否详细描述，并解释公开替代品为何不满足研究需求。

计算实验：

- 是否报告开发阶段每个超参数尝试的范围、数量和最终选择标准。
- 数据预处理代码是否提供。
- 运行和分析实验所需源码是否提供。
- 新方法代码是否带有与论文步骤对应的注释。
- 随机 seed 生成和分配方法是否足以复现。
- 是否说明 GPU/CPU 型号、内存、操作系统、库和框架版本。
- 是否正式定义并解释评价指标。
- 是否报告每项结果的运行次数。
- 是否报告方差、置信区间或分布信息，而不是只给平均值。
- 性能变化是否使用适当统计检验。
- 是否列出所有最终超参数。

### 14.3 “以后公开”不算当前证据

- AAAI-27 明确要求审稿人忽略 “will release after acceptance/publication”
  一类承诺。
- 没有随投稿提供的代码、数据和材料，应按不可获得处理。
- 关键复现材料应在 code/data supplement 截止前上传。

## 15. 多重投稿、重叠投稿与科研诚信

### 15.1 同时投稿

- **[投稿硬性]** 在 AAAI-27 截止时，论文不得同时处于其他 archival
  conference 或 journal 的审稿、录用或正式发表状态。
- arXiv 等 preprint server 允许。
- Non-archival workshop 通常允许。
- 从其他 venue 撤稿后再投 AAAI，必须在 AAAI 提交前完成撤稿。
- AAAI 投稿后，在收到决定或正式撤稿前，不能把相同或实质相似工作投往其他
  archival venue。

### 15.2 Overlap 和 thin slicing

以下行为可能导致 summary rejection：

- 对同一论文做 cosmetic rewrite 后多投。
- 把一个贡献切成多个增量很小的投稿。
- 按方法、数据集、应用领域、分析或 presentation 切成多篇，而合并为一篇
  更合理。
- 提交 obfuscated duplicate 或 “alternative universe” 版本。
- 多篇具有重叠作者的论文如果技术内容高度重叠，会被一起评估 novelty。
- 如果其中一篇的发表会使另一篇变成不足够新颖或增量过小，可能全部被
  summary rejected。

### 15.3 伦理与 AAAI-27 特别强调的违规

AAAI-27 明确列举的高风险行为包括：

- Plagiarism 和 self-plagiarism。
- 平行 near-duplicate 或 duplicate submissions。
- 使用 LLM 做 cosmetic rewrite 来获取多个 “lottery tickets”。
- 在论文中加入针对 AI review system 的 prompt injection。
- 试图诱导系统泄露、偏置、重分配或暴露审稿信息。
- 组织 reciprocal reviewing 或协调打分。
- 伪造 reviewer identity 或 sock-puppet account。
- Shotgun submission 或规避提交上限。
- 对 reviewer、SPC、AC、ethics chair 或 program chair 施压。

处罚可能包括 paper desk rejection、撤稿以及多年禁止参与 AAAI。

## 16. 生成式 AI 的使用

- AAAI-27 允许作者审慎使用 LLM、图像生成器等工具辅助准备论文。
- 所有作者对最终内容承担完整责任。
- 必须逐项核实事实、数字、公式、引用和实验描述。
- 不得出现未署名抄袭、虚构引文或不可验证来源。
- AI 不应被列为作者。
- 生成式 AI 的使用不能替代作者对学术诚信、版权和研究伦理的责任。
- 论文中不得包含 prompt injection、隐藏指令、白色文字或企图操纵自动审稿
  系统的内容。

## 17. Review Criteria

AAAI Main Track 重点考察：

- Contribution 的 significance。
- Novelty。
- 理论和/或实证 soundness。
- Claim 与证据是否匹配。
- 对 AAAI community 的 relevance。
- Exposition clarity。
- Responsible research practice。
- Reproducibility。

可接受的贡献类型包括：

- Theoretical。
- Methodological。
- Algorithmic。
- Empirical。
- Integrative。
- Critical analysis。

AAAI 不只接受刷新 SOTA 的论文。提出重要新问题、新评估对象、新研究方向或
揭示既有假设缺陷的扎实工作也可以成立。但相比只在狭窄子领域做小幅增量的
工作，AAAI 更偏好具有更广泛意义的贡献。

## 18. 审稿版与 Camera-Ready 的区别

### 18.1 审稿版

- 使用 `[submission]`。
- 匿名作者和单位。
- 清理 PDF metadata。
- 不放 acknowledgements。
- 不显示 copyright footer。
- 不需要 copyright form。
- Review submission 阶段只要求主 PDF；checklist、supplement 和 code 在
  OpenReview 对应字段分别上传。

### 18.2 Camera-Ready

- 去掉 `submission` option，恢复真实作者和单位。
- Copyright notice 由 style 自动生成，不得关闭。
- 提交有效 copyright form 或 AAAI 指定的 distribution license。
- Acknowledgments 放在 References 前，不编号，建议不超过三句话。
- 使用 `aaai2027.sty` 和 `aaai2027.bst`。
- 源码与 PDF 必须完全一致。
- 源码会由 AAAI 重新编译。

### 18.3 Camera-Ready 源码包

- 单一 `.tex` 主文件。
- 不允许用 `\input` 拆分正文 section。
- `.bib` 是允许的唯一文本例外。
- 包含实际使用的 figure 文件。
- 不包含未使用图、额外 `.tex`、截图、临时导出物或 instruction 文件。
- 必须能在标准 TeX Live 2020 环境编译。
- 最终压缩包使用 `.zip`。
- Author Kit 给出的 archive 上限为 10 MB。
- Source file 按第一作者 family name 命名。
- Author Kit 对 `.aux/.bbl/PDF` 的表述存在一定交叉；最终应以 camera-ready
  上传表单要求为准。至少保留最终 PDF、`.bbl`、`.bib` 和可独立编译源码，
  不要提交 `.log`、截图或无用 build artifact。

## 19. 常见直接失败点

### 19.1 可能导致删除或 summary rejection

- Placeholder title/abstract。
- 摘要截止后实质性替换研究主题。
- 超过作者提交数量上限。
- 添加未经允许的新作者。
- 同时投其他 archival venue。
- 重复投稿、thin slicing 或 overlap 过高。
- 伦理违规、抄袭、虚构文献、prompt injection。
- 未按 deadline 提交。

### 19.2 高格式风险

- 正文超过 7 页。
- 第 8–9 页含非参考文献内容。
- A4 而不是 US Letter。
- 不使用 AAAI 双栏模板。
- 主文或图片含 Type 3 字体。
- 图、表或公式越过 margin/gutter。
- 使用 `pgfplots`、`hyperref`、`geometry`、`titlesec` 等禁用 package。
- 表题放在表上方。
- 图中文字小于 9pt。
- Caption 小于 10pt。
- 使用 `resizebox` 缩表。
- 使用 `trim/clip` 伪裁图。
- 图片只有颜色差异，灰度不可读。
- 使用低于 0.5pt 的实际绘制线。
- 使用负间距、压缩行距或人工分页挤页数。
- PDF 有页码、页眉、页脚、密码、bookmark 或个人 metadata。

### 19.3 高评审风险

- 关键证明或实验只在 supplement。
- 图表没有正文引用和结论解释。
- Claim 比证据更强。
- 只报均值，不报 variance、CI 或 run count。
- 未说明 seeds、超参数、硬件和软件环境。
- 把 test set 用于选择方法、阈值或是否报告结果。
- 失败结果被隐藏，或只报告有利子集。
- 直接竞争工作缺失。
- 只承诺接收后开源。

## 20. 提交前自动检查命令

以下命令用于本地 QA，不替代人工逐页检查。

### 20.1 编译

```powershell
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

若使用 BibTeX：

```powershell
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
bibtex paper
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

### 20.2 检查 LaTeX log

```powershell
Select-String -Path paper.log -Pattern `
  'Overfull|Float too large|undefined|LaTeX Warning|Package .* Warning'
```

合格目标：无 overfull、无 undefined reference/citation、无关键 warning。

### 20.3 检查字体

```powershell
pdffonts paper.pdf
```

合格目标：

- `emb` 全部为 `yes`。
- 不存在 `Type 3`。
- 图中的字体也必须嵌入。

### 20.4 检查页数和页面尺寸

```powershell
pdfinfo paper.pdf
```

合格目标：

- `Pages` 不超过 9。
- `Page size` 为 612 × 792 pt，即 US Letter。
- 文件未加密。

### 20.5 扫描禁用源码模式

```powershell
rg -n `
  'pgfplots|\\usepackage\{tikz\}|\\usepackage\{hyperref\}|\\clearpage|\\newpage|\\pagebreak|\\resizebox|\\vspace\s*\{\s*-|\\vskip\s*-' `
  paper.tex
```

还应人工检查 package 列表和任何改变 layout/spacing/font 的自定义宏。

### 20.6 最终视觉检查

- 把 PDF 每页渲染为 PNG。
- 检查所有页是否有越界、重叠、空白异常和孤立 section heading。
- 单独渲染灰度版本。
- 以 100% 和打印尺寸检查图中文字。
- 检查第 7 页最后一行和第 8 页第一行。
- 检查 References 后没有任何内容。

## 21. 最终逐项勾选表

### 21.1 OpenReview

- [ ] 所有作者使用唯一且完整的 OpenReview profile。
- [ ] 作者总投稿数没有超过 10。
- [ ] 标题和摘要不是 placeholder。
- [ ] PDF 标题/摘要与 OpenReview 字段一致。
- [ ] 作者名单、顺序、通信作者和 conflicts 已冻结。
- [ ] 已在 deadline 前完成提交。
- [ ] 已通过 OpenReview `Email` 功能保存提交确认。

### 21.2 匿名

- [ ] 主文没有作者、单位、邮箱和 acknowledgements。
- [ ] 使用 `\usepackage[submission]{aaai2027}`。
- [ ] PDF metadata 已清理。
- [ ] 自引采用第三人称。
- [ ] Supplement、代码、README、路径和链接没有泄露身份。
- [ ] 文件名没有个人或单位信息。

### 21.3 页数与结构

- [ ] 主 PDF 不超过 9 页。
- [ ] 非 references 内容不超过 7 页。
- [ ] 第 8–9 页只有 references。
- [ ] References 位于论文最后。
- [ ] 没有用人工分页或负间距挤页面。
- [ ] Ethical Statement 如有，位于 7 页正文内。

### 21.4 PDF 与 LaTeX

- [ ] US Letter、AAAI 双栏。
- [ ] PDF version 至少 1.5。
- [ ] PDF 无密码、页码、页眉、页脚、bookmark。
- [ ] 所有字体嵌入且无 Type 3。
- [ ] 无 overfull、undefined citation/reference 或关键 warning。
- [ ] 未修改 `aaai2027.sty`。
- [ ] 未使用禁用 package/command。
- [ ] 正文 10pt/12pt，没有压缩字体或行距。

### 21.5 图

- [ ] 所有图是 PDF/PNG/JPG。
- [ ] 位图至少 300 dpi。
- [ ] 主源码不含 pgfplots。
- [ ] 未使用 trim/clip/viewport。
- [ ] 图中文字至少 9pt。
- [ ] Caption 位于图下方且为 10pt Roman。
- [ ] 实际 stroke 至少 0.5pt。
- [ ] 灰度和色觉障碍情况下可区分。
- [ ] 图例、文字、marker 和曲线无重叠。
- [ ] 每张图均被正文明确引用和解释。

### 21.6 表

- [ ] Caption 位于表下方。
- [ ] Caption 为 10pt Roman。
- [ ] 表体为 9–10pt。
- [ ] 未使用 resizebox/scalebox。
- [ ] 表未越界。
- [ ] 重点加粗有明确语义。
- [ ] 每张表均被正文明确引用和解释。

### 21.7 内容与复现

- [ ] 所有主要 claim 都有正文证据。
- [ ] Critical proof/experiment 不只放 supplement。
- [ ] 报告 run count、seed、variance/CI 和统计检验。
- [ ] 报告硬件、操作系统和库版本。
- [ ] 报告最终超参数和开发选择标准。
- [ ] Test data 没有参与方法选择。
- [ ] Reproducibility Checklist 已完整填写并单独编译。
- [ ] Code/data/supplement 已在对应 deadline 前上传。
- [ ] 没有只承诺 acceptance 后公开。

### 21.8 诚信与重叠

- [ ] 不存在 simultaneous archival submission。
- [ ] 与其他同作者论文具有清晰、足够大的贡献边界。
- [ ] 没有 thin slicing、near duplicate 或 cosmetic rewrite。
- [ ] 所有引用真实、准确、可核查。
- [ ] 没有 plagiarism、自我抄袭或未注明复用。
- [ ] 没有 prompt injection、隐藏指令或操纵审稿系统的内容。

## 22. 本项目建议的最终冻结流程

1. 冻结题目、摘要、作者和 OpenReview 字段。
2. 编译主文两遍并检查 log。
3. 逐页检查 7 页正文和 reference-only 页面。
4. 对主文和两张正式图运行 `pdffonts`。
5. 渲染彩色与灰度 PDF，逐页人工审阅。
6. 核对每个 figure/table label 都在正文出现。
7. 核对每个主要 claim 都有理论、实验或明确 boundary。
8. 编译并逐项检查 Reproducibility Checklist。
9. 对 supplement、code/data archive 做匿名和 metadata 审计。
10. 在 OpenReview 完成上传后下载回传文件，重新打开并核对 hash、页数和视觉效果。
11. 使用 OpenReview `Email` 功能保存最终提交确认。
12. 直到 deadline 前，不再进行未经完整回归检查的排版或图表修改。
