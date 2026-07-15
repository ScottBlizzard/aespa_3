# Core Audit Resolution Ledger

This ledger responds to `AAAI_3_CORE_AUDIT_20260713.md`. It treats the audit as
a technical review, not as an instruction to maximize the apparent claim.

| Audit issue | Resolution evidence | Status | Manuscript consequence |
|---|---|---|---|
| EpiCF feature availability/timing/cost was undefined. | `feature_availability_contract_20260713.md`; contract-aware evaluator; unavailable-prefix unit tests; frozen N50 preregistration and 60-unit result. | Resolved; N50 is partially robust | Name benchmark-visible and deployment-visible inputs separately; claim official-interface, not deployment-interface, robustness. |
| Counterfactual outcome prefixes exceeded the official baseline input interface. | `official_covariates` replaces the scenario outcome prefix with the factual prefix while retaining official scenario covariates. | Both 15-unit task grids valid; all eight discovery intervals exclude zero and both frozen negative-result patterns pass | Legacy paired-scenario inputs are no longer necessary for the scoped official-interface result. |
| Scenario S/E/R/M states may be benchmark-visible but not deployment-available. | `deployment_factual` removes every `seir_*` channel and supplies only factual public covariates plus alternative policy. | Both grids valid; multi-policy passes, single-policy has four positive means but only B40 excludes zero | Deployment robustness is not established and is explicitly disallowed in the manuscript. |
| Five fold-model units were easy to read as fifteen external replicates. | N51 reports five fold effects and model seeds nested within folds; every LOFO analysis is stored. | Resolved analytically | State five top-level folds everywhere; never call 15 units independent domains. |
| N43 and N45 share county partitions. | Evidence ledger and README identify N45 as an outcome-sealed same-EpiCF policy shift. | Documentation resolved; paper wording queued | Do not call N45 a second independent domain. |
| N48 reuses N45 selections/test folds. | Replay validator confirms 240/240 trajectories; report labels N48 post-confirmation fixed-selection sensitivity. | Resolved | Do not call N48 fresh confirmation. |
| Per-cell intervals were not simultaneous confidence regions. | N51 max-deviation sensitivity covers 6 readers x 4 budgets within each metric. | Resolved analytically | Retain pointwise labels for original cells; only discovery at B30/B60/B120 excludes zero simultaneously for all readers. |
| Fold-level heterogeneity was hidden by aggregate intervals. | N51 fold and LOFO CSVs. Discovery remains positive at every budget in all five LOFO runs; support failure remains in all five. | Resolved | Report robust discovery ordering and heterogeneous risk direction together. |
| Git/release snapshot lagged the evidence. | Pinned minimal environments, full server package provenance, one-entry reproduction pipeline, formal validators, deterministic SHA-256 manifest and cross-platform verifier. | Resolved: 14-step rebuild passed and 543 SHA-256 entries verified | The frozen local snapshot is reproducible; Git publication remains a separate submission action. |
| Novelty is bounded by related audit-to-repair and informative/representative acquisition work. | Existing collision ledger and Branch-C paper remove generic hybrid/selector novelty. | Resolved by scope, not by claiming priority | Novelty remains the same-budget dual-utility conflict, unique finite separation, and registered support-falsification sequence. |
| No successful general prefix-extendible, group-aware algorithm or genuinely independent ranking domain. | None. N50 intentionally does not address this. | Open ceiling limitation | Submission may be a strong scoped negative-result/audit-principle paper; it is not a universal method paper. |

## Objective readout

The audit did not identify a post-anchor label leak: selection never reads
queried outcomes before acquisition. It did identify a real protocol ambiguity
because the legacy representation used simulator-provided counterfactual
prefixes. N50 resolves the official-interface ambiguity but not the stronger
deployment question. Under official covariates, both task patterns pass their
frozen gates. Without simulator states, interacting-policy evidence survives,
whereas single-policy discovery uncertainty widens enough to fail the frozen
preservation gate.

N51 materially strengthens the five-fold result but does not create more
independent domains. The release work closes artifact risk but does not increase
scientific novelty. The two true ceiling items remain an independently sourced
acquisition-ranking domain and a successful algorithm with a guarantee matched
to its correction learner and deployment groups.

Final release audit: 68 tests pass; all N43/N45/N48/N50 validators pass; the
formal reproduction entry point passes 14 steps and exactly rebuilds the
canonical N50/N51 decisions; the eight-page PDF has seven body pages with
References first on page 8 and no overfull or unresolved-reference warnings;
the release manifest records 15/15/15/15/60 formal files and verifies 543
SHA-256 entries.
