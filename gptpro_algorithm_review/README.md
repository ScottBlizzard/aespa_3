# GPT Pro Algorithm-Breakthrough Review Package

## Purpose

This package is a self-contained handoff for a reviewer who has never seen the
project, its internal experiment IDs, or any previous conversation. It is
focused on redesigning the algorithmic contribution of the paper:

> Finding Failures Is Not Fixing Them: The Discovery--Correction Conflict in
> Time-Series Intervention Audits

The current paper is a strong negative-result/principle paper, not a successful
method paper. The final strict review scored novelty 8.2/10, technical
soundness 8.9/10, empirical evidence 8.8/10, reproducibility 9.3/10, and
algorithmic contribution only 5.8/10. The goal here is to determine whether a
genuinely new, reader-aligned acquisition algorithm can raise that ceiling
without hiding the failed branches or tuning on viewed reserves.

This is not a request for cosmetic modules, weighted sums, or another
retrospective selector sweep. A proposed method must survive the collision
boundary, query-time information contract, adaptive-selection problem, and a
fresh prospective test.

## Read In This Order

### 0. Zero-context onboarding

```text
gptpro_algorithm_review/PROJECT_PRIMER.md
```

Do not treat labels such as `N43`, `reader`, or `reserve` as prior knowledge.
The primer defines the task, datasets, metrics, theorem scope, algorithm
timeline, and evidence-isolation boundary before any review begins.

### 1. Current paper and top-level decision

```text
aaai2027/paper.pdf
aaai2027/paper.tex
experiment_report.md
analysis/n63_final_decision_20260713.md
analysis/n63_post_n62_strict_review_20260713.md
analysis/n64_theory_flow_audit_20260713.md
```

### 2. Compact algorithm diagnosis

```text
gptpro_algorithm_review/ALGORITHM_FAILURE_MAP.md
analysis/n60c_closest_work_boundary_20260713.md
analysis/n55_closest_work_matrix_20260713.md
analysis/n56_adaptive_bias_collision_matrix_20260713.md
analysis/n45_novelty_collision_matrix_20260711.md
analysis/feature_availability_contract_20260713.md
```

### 3. Decisive failed method branches

```text
analysis/n35_ens_confirmation_10pool_20260711.md
analysis/n41_icas_confirmation_20260711.md
analysis/n43_epicf_icas_transfer_policyfixed_20260711.md
analysis/n45_rcas_multi_confirmation_20260711.md
analysis/n48_correction_readout_robustness_20260712.md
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
```

### 4. Theory and claim boundary

```text
theory_proofs.md
analysis/n61_linear_reader_separation_20260713.md
analysis/n62_linear_alignment_characterization_20260713.md
analysis/n59b_closest_work_and_claim_boundary_20260713.md
AAAI_3_CORE_AUDIT_20260713.md
analysis/core_audit_resolution_20260713.md
review/n49_integrated_strict_review_20260712.md
```

### 5. Implemented algorithm families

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

The matching `src/test_*.py` files and the N61/N62 tests under `scripts/` make
the invariants executable. Read implementation only after understanding why
the corresponding scientific branch failed.

### 6. Literature records

```text
papers/literature_review.md
papers/n28_closest_work_ledger_20260711.md
papers/n55/README.md
papers/n55/paper_index.csv
papers/n56/README.md
papers/n56/paper_index.csv
papers/n59/README.md
papers/n59/paper_index.csv
papers/n60/README.md
papers/n60/paper_index.csv
aaai2027/references.bib
```

The repository contains indexes and collision analyses, not a redistribution
of every literature PDF. Verify global novelty independently against current
primary sources.

## Evidence Discipline

- N43/N45/N48/N50 and N53--N60 outcomes have been viewed. They may diagnose or
  falsify a proposal, but cannot confirm a newly designed method.
- The old N54 reserve remains sealed and is not authorized by any retrospective
  replay.
- A new algorithm requires a written preregistration, frozen code/configuration,
  fresh development data where needed, and an untouched generator family or
  independent acquisition-ranking domain for confirmation.
- No unqueried intervention outcome, false-claim label, or quantity derived
  from it may enter query-time scoring, feasibility, tuning, or stopping.
- The same costly paired outcomes must count as discoveries and must be the
  only outcome labels available to the declared correction procedure, unless
  the paper explicitly changes the problem and pays for that change in its
  claim.

## Prompt

Use `gptpro_algorithm_review/PROMPT.md` verbatim. Its output contract requires
exact equations, pseudocode, theorem targets, collision checks, prospective
gates, and abandonment criteria. It permits a radical rewrite, but not a
generic recommendation or a method claim manufactured from already viewed
results.

## Deliberately Excluded

- credentials and local keys;
- raw datasets, model weights, and bulk output records;
- LaTeX build byproducts;
- literature PDFs already represented by manifests and indexes;
- historical plots that do not affect the algorithm decision.

The full readable experiment ledger remains in `experiment_report.md`; the
package points to decisive artifacts so that a long-context reviewer can audit
the conclusion without being buried in raw records.
