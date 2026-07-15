# N53 Prefix-Extendible Search Outcome

Date: 2026-07-13

## Decision

N53 is a preregistered `PIVOT`. It does not authorize N54.

The exact completion layer worked. The primary reservoir reader did not finish
the frozen 5 x 3 matrix, and the stable VAR sensitivity did not pass the method
gate. The result separates three claims that must not be conflated:

1. a query prefix can retain an exact terminal coverage/group completion;
2. a frozen audited reader can remain numerically valid on every candidate;
3. the completed query set can support stable held-out correction.

N53 establishes the first item, but not the second or third.

## Locked Environment and Verification

The server environment was frozen at:

```text
Python 3.11
Interfere 1.0.2
NumPy 1.26.4
OR-Tools 9.14.6206
protobuf 6.31.1
```

OR-Tools 9.15 was rejected because it forced NumPy 2.x, conflicting with the
locked Interfere stack. The final environment passed `pip check`.

Verification completed before formal aggregation:

```text
server: 24 targeted tests passed, including real Interfere and CP-SAT tests
local:  19 targeted tests passed, 5 server-dependency tests skipped
summary: 2 aggregation/gate tests passed
```

Random small instances matched brute-force feasibility, exact group k-center
matched exhaustive enumeration, and repeated runs returned the same verified
witnesses.

## Formal ResComp Run

Run directory:

```text
outputs/n53_interfere_20260713b
```

Fourteen of the 15 preregistered outer-unit-by-seed cells completed. The missing
cell was `outer_unit=2, model_seed=2`. On candidate
`PlantedTank1/pool/burn2050`, the frozen reservoir parameters were:

```text
ridge_alpha = 0.0001
spect_rad   = 0.9
sigma       = 0.1
delta       = 0.01
```

The first-anchor selection CV RMSE was 0.638, but the candidate factual CV RMSE
was 2.57e6. The true train, control, and intervention trajectories were finite
and bounded below 234 in absolute value. An isolated rerun emitted LSODA's
`Excess work done` warning and produced a finite but numerically explosive
intervention prediction with maximum magnitude 1.58e7. The upstream reader
uses its explicitly seeded internal RNG; this was not a missing simulation
seed. No reader, seed, system, or candidate was removed.

Therefore:

```text
reader gate:         FAIL
formal method gate:  NOT_EVALUABLE
decision:            PIVOT
```

The 14 completed cells are descriptive complete-case evidence only. Their
equal-unit CP-ENS minus exact group k-center discovery contrasts were:

| Budget | Mean difference | Pointwise 95% interval |
|---:|---:|---:|
| 5 | +0.13 | [-0.13, +0.47] |
| 10 | +0.40 | [0.00, +1.07] |
| 20 | +1.03 | [+0.20, +1.97] |
| 40 | +2.10 | [+0.73, +3.73] |

Only B40 retained a positive lower bound under the four-budget max-deviation
sensitivity. CP-ENS retained 87.1--89.3% of unconstrained ENS discoveries, but
the primary ridge correction gate still failed: pooled false-risk excess was
`+0.016, +0.006, +0.0203, +0.0037`, and trajectory-RMSE excess was positive by
`1.24e8, 8.36e7, 1.28e7` at B5/B10/B20. ExtraTrees passed the false-risk
sensitivity while standardized 5-NN failed at larger budgets. These unstable,
learner-dependent correction outcomes cannot support a successful selector
claim.

## Frozen VAR Sensitivity

Run directory:

```text
outputs/n53_interfere_20260713_var
```

All five outer units completed with finite artifacts. The infrastructure gate
passed, but only three of five units had at least two mixed-label systems, so
the primary-style reader diversity condition failed. More importantly, the
method pattern was negative even under this stable reader:

| Budget | CP-ENS - k-center discoveries | CP-ENS / ENS discoveries | Ridge false-risk excess |
|---:|---:|---:|---:|
| 5 | +0.00 | 0.680 | -0.024 |
| 10 | +0.00 | 0.780 | -0.022 |
| 20 | +0.40 | 0.770 | -0.032 |
| 40 | +1.60 | 0.806 | +0.046 |

Failure-mass herding Pareto-dominated CP-ENS at B5, B10, and B40. Neither 5-NN
nor ExtraTrees preserved the all-budget `+0.02` risk condition. VAR therefore
does not rescue the proposed method; it is recorded as `SENSITIVITY_ONLY`.

## Certificate Result

Across the 14 completed ResComp cells and five completed VAR cells:

```text
exact k-center UNKNOWN states:       0
hidden-label invariance violations:  0
accepted-prefix completion failures: 0
terminal CP-ENS certificate failures:0
```

This validates the implementation-level theorem: retaining a verified size-B
completion witness after every accepted query makes every prefix B-extendible,
and at step B the selected set itself satisfies the frozen coverage and group
constraints. It does not imply correction stability, low leverage, bounded
reader output, or a discovery-correction Pareto improvement.

## Consequence for the Algorithm

Support coverage and group balance are geometric properties of the input set.
Correction quality depends on the geometry of the declared correction model
and on bounded reader/residual behavior. A stronger method must therefore make
the correction design itself part of the terminal feasibility certificate.
The next method may reuse the completion-oracle machinery, but it may not tune
N53's radius, quotas, reader, budgets, or remove the failed cell.

Before another outcome is opened, the next protocol must freeze:

```text
a process-order reader stability gate;
a bounded-influence correction target/readout;
a terminal information or leverage certificate tied to that readout;
the exact scope of the theorem under bounded residual/model assumptions;
fresh development and prospective generator-family splits;
strong optimal-design and adaptive-search baselines.
```

The old N54 burns remain sealed. A new method is not permitted to inherit N54
authorization from N52 because N53 failed its preregistered gate.

## Canonical Artifacts

```text
analysis/n53_rescomp_development_20260713_decision.{md,json}
analysis/n53_rescomp_development_20260713_{summary,contrasts,within_system,lofo}.csv
analysis/n53_rescomp_output_validation_20260713.json
analysis/n53_var_sensitivity_20260713_decision.{md,json}
analysis/n53_var_sensitivity_20260713_{summary,contrasts,within_system,lofo}.csv
analysis/n53_var_output_validation_20260713.json
outputs/n53_interfere_20260713b/results/n53_rescomp_completion_manifest.json
outputs/n53_interfere_20260713b/results/n53_u2_rescomp_s2_reader_failure_diagnostic.json
outputs/n53_interfere_20260713_var/results/n53_var_completion_manifest.json
```

Both immutable run manifests pass their artifact contracts and record
`n54_reserve_opened=false`.

## Post-Decision Target Diagnosis

A post-hoc development-only replay, stored separately in
`analysis/n53_effect_attainability_20260713.md`, shows why the correction layer
failed. Group-free full-pool ExtraTrees predicts scalar true mean effects with
false-claim rates 0.089 (ResComp) and 0.070 (VAR), and observable-feature
false-label AUC is 0.966/0.989. The 40-step residual target remains unstable.
Replaying the frozen N53 selections through this scalar reader improves
absolute correction but still leaves CP-ENS more than `+0.02` worse than exact
k-center at some budgets. This diagnosis does not alter the N53 `PIVOT`; it
only changes the target that a separately preregistered N55 method may study.
