**Review for AAAI 2027**  
**Title:** A Forecast Is Not an Intervention: Active Causal Stress-Testing of Time-Series Foundation Models  
**Recommendation:** Weak Accept (Borderline to Accept)  
**Overall Score:** 6 / 10  
**Confidence:** 4 / 5  

### Summary
The paper studies the mismatch between observational forecasting skill of time-series models (including foundation-model-style architectures) and their ability to support interventional / counterfactual claims (“forecast–intervention gap”). It introduces:
- **FI-Bench**: controlled paired observational/interventional trajectories generated from known SCMs with deliberately designed traps (common driver, proxy, delayed effect, regime switch, seasonal confounding).
- Separate evaluation axes (forecast RMSE, do-trajectory RMSE, treatment-effect error, false do-claim rate, graph recovery).
- **ACST**: an active probe-selection score that prioritizes interventions likely to expose confident false do-claims under a limited label budget.
- A simple **calibrated gated repair** procedure (effect gate + lightweight ridge probe on frozen representations + edited-context features) that converts a small number of intervention labels into lower false-claim rates.

Experiments on synthetic FI-Bench (Ridge VAR, pooled multivariate Transformer, Chronos-small via wrapper) plus an external EpiCF paired counterfactual scenario show clear separation of claim types, that ACST finds false claims faster than random, that gated repair can drive false-claim rates near zero on the main split, and that the method has measurable boundaries (regime-switch hold-out, amplitude shift, selector instability on EpiCF, etc.). The paper is deliberately conservative: it frames everything as an *audit / stress test*, not causal identification or certification, and includes an explicit “reviewer-facing evidence map” (Table 7).

### Strengths
1. **Timely and well-motivated problem.** With the rapid adoption of Chronos / TimesFM / MOMENT-style models, the risk that strong forecasting numbers will be over-interpreted as intervention evidence is real and under-discussed in the TSFM literature. Framing the issue as distinct *claim types* (Table 1) rather than a single “causal score” is valuable.

2. **Clean experimental design philosophy.** The traps are diagnostic rather than “realistic-for-realism’s-sake.” Leave-one-trap-out, regime-label recovery, amplitude shift, dimensional augmentation, and the EpiCF external check together give a credible picture of when the repair works and when it fails. Reporting boundaries explicitly (Fig. 3, Tables 3–4) is more scientific than hiding them.

3. **Useful separation of axes.** Showing that DYNOTEARS can recover graphs well while do-trajectory / treatment-effect fidelity remains a different question (and that low forecast RMSE coexists with high do-error) is a concrete contribution. The “evidence map” in Table 7 is unusually clear and should reduce over-claiming by readers and reviewers.

4. **Practical audit framing.** ACST + gated repair is lightweight, budget-aware, and does not pretend to be a general causal discovery algorithm. The two-stage gate is a sensible safeguard against over-fitting active labels on zero-effect traps.

5. **Writing and presentation.** Abstract, introduction, and the evidence map are clear. Figures 1–3 and the core tables communicate the main message efficiently. The limitations section is honest.

### Weaknesses
1. **“Foundation models” claim is overstated.** The strongest neural results come from a pooled multivariate Transformer trained from scratch on the observational series of FI-Bench, not from large pretrained TSFMs. Chronos appears only via a univariate wrapper; TimesFM, MOMENT, Moirai, etc. are essentially absent. This weakens the title and the implied relevance to the current TSFM literature. A reader can reasonably ask: “Does the same gap appear in the actual large models people deploy?”

2. **Almost entirely synthetic + agent-based.** FI-Bench SCMs + EpiCF (calibrated agent-based) give excellent control, but the paper never demonstrates that the diagnosed failures or the repair procedure transfer to real observational time series with partial / noisy / high-dimensional interventions. The “next step” mentioned in the conclusion is important; without it the practical impact remains limited.

3. **Repair method is preliminary and somewhat ad-hoc.**  
   - The gate + ridge probe is simple and works on the reported splits, but there is little analysis of why this particular architecture, what capacity is needed, how it scales with dimension / horizon / number of variables, or comparison to stronger alternatives (e.g., small fine-tuned heads, conformal adjustment, or even simple residual correction).  
   - It fundamentally requires intervention labels; the “active” part only chooses *which* labels to request. The paper is careful about this, but the title and abstract still risk being read as a more general causal fix.

4. **ACST acquisition function is basic.** \( s_{\text{ACST}}(i) = |\hat{\tau}_i| / (E_{\text{forecast}}(i)+0.05) \) is intuitive but crude. There is limited exploration of alternatives, uncertainty-aware scores, or sequential (adaptive) selection beyond the reported budget curves. Sensitivity is mentioned but not deeply characterized.

5. **Missing or light comparisons.**  
   - Stronger causal baselines for *do-trajectory / treatment-effect* prediction (beyond graph recovery methods) would strengthen the paper.  
   - More ablation on the edited-context rollout protocol itself and on how much of the gap is simply distribution shift vs. missing causal structure.  
   - Hyper-parameters, exact SCM generation details, training protocols, and statistical significance / variance across more seeds are thin in the main text (presumably in an appendix, but the provided manuscript feels incomplete on reproducibility).

6. **Incremental novelty.** The high-level observation that “forecast ≠ intervention” is well-known. Active intervention design and counterfactual sequence models already exist. The specific combination (TSFM audit framing + diagnostic FI-Bench + ACST + gated repair + explicit multi-axis reporting) is new and useful, but not a conceptual breakthrough. For a top venue this is acceptable if the empirical package is compelling; currently it is solid but not overwhelming.

### Detailed Comments & Questions
- **Edited-context rollout.** This is a reasonable black-box stress-test interface for models never trained as causal models. Please quantify how sensitive results are to the exact editing mechanism (hard replacement vs. soft, multi-step vs. single-step, etc.).
- **False-claim definition.** The three failure modes (wrong sign, spurious nonzero, excessive deviation) are sensible, but the thresholds matter. Sensitivity analysis or ROC-style curves would help.
- **Why only these five traps?** Are there important failure modes (e.g., unobserved confounding of different structure, non-stationarity beyond regime switch, selection bias) that should be added to FI-Bench?
- **Computational cost / scalability.** How expensive is ACST probe scoring + gated repair when the series is high-dimensional or the candidate intervention set is large?
- **EpiCF results.** The selector instability across splits (Fig. 3D) is a useful negative result. Can you characterize when feature-diverse vs. random selection helps?
- **Reproducibility.** Please release the exact FI-Bench generators, the pooled Transformer training code, and the ACST/repair pipeline. Without them the diagnostic value is hard to build upon.
- Minor: some numerical claims in the abstract/intro are repeated almost verbatim later; a tighter write-up would help. Also check that all cited 2024–2026 arXiv preprints are consistently referenced.

### Scores (AAAI-style)
- **Soundness / Technical Quality:** 7  
- **Novelty / Originality:** 6  
- **Significance / Impact:** 7  
- **Clarity / Presentation:** 7  
- **Empirical Evaluation:** 6  
- **Overall:** 6  

### Recommendation Rationale
This is a careful, well-framed, and useful paper that will help the community stop conflating forecasting skill with interventional competence. The multi-axis audit philosophy, diagnostic traps, and explicit boundary reporting are strengths that many “causal foundation model” papers lack.  

However, the gap between the ambitious title (“Time-Series Foundation Models”) and the actual experiments (mostly synthetic + simple models), the preliminary nature of the repair method, and the lack of real-world transfer keep it from a clear Accept. With (1) evaluation of 2–3 actual large pretrained TSFMs, (2) at least one real or semi-real dataset with known interventions, and (3) stronger analysis/ablation of the repair stage, this would become a solid Accept.  

As currently written I lean **Weak Accept** and would fight for the paper if the discussion phase shows that the community values the diagnostic framing highly. I would not be upset if it were rejected for “not enough foundation-model or real-data evidence,” but I would also not be surprised if it is accepted after minor revisions because the problem and the evidence-separation contribution are timely.

**Minor revision requests (if accepted):** expand real-TSFM experiments, release code/generators, tighten the foundation-model claims, add more statistical detail on variance across seeds/splits.