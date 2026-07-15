# N45 Novelty Collision Matrix

Date: 2026-07-11

This matrix prevents the final paper from claiming any ingredient already
owned by adjacent work. A check means the paper explicitly optimizes or studies
the property, not that the property could be added informally.

| Work | Budgeted rare-failure discovery | Downstream repair/adaptation | Same acquired outcomes serve both | Paired intervention outcome query | Prefix-wise correction support | Zero-retuning cross-domain test |
|---|---:|---:|---:|---:|---:|---:|
| ENS active search | yes | no | no | no | no | no |
| ProEval | yes | no (estimation) | no | no | no | no |
| Uncertainty Herding | no (uncertainty/coverage) | yes (predictive learning) | yes | no | no | no |
| HiBug2 | slice discovery | yes | partly: queried slice data repairs | no | no | no |
| AuditDM | generated failure discovery | yes | yes: generated weaknesses rectify | no; annotation-free synthesis | no | no |
| FCCM | no | yes (treatment-effect estimation) | no discovery utility | treatment outcomes | radius risk objective, not a search constraint | no |
| Causal-BALD / Type-S acquisition | no | yes | no discovery utility | treatment outcomes | no | no |
| ICAS/RCAS protocol | yes | correction readout | yes | yes | yes | yes, with failures retained |

## Defensible Novelty Sentence

```text
We do not introduce active failure discovery, active model repair, informative-
representative acquisition, or causal coverage in isolation. We study the
previously untested constraint created when each expensive paired intervention
outcome must count immediately as a discovered false claim and then serve as
training data for held-out claim correction under the same budget. We show
that the two utilities can separate without bound and test a prefix-wise
support-constrained active-search response without domain retuning.
```

The last sentence is permitted only if the final method passes its registered
confirmation gates. If it does not, replace "response" with "attempts" and make
the repeated transfer failure part of the empirical contribution.
