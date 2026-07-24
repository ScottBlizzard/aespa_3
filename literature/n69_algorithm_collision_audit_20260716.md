# N69 Algorithm-Collision Audit

Date: 2026-07-16

Decision: `RETAIN_NARROW_READER_GUARD; REJECT_GENERIC_STICKY_NOVELTY`

## Search Target

The audit searched primary papers for four possible collisions: nonconvex
oracle averaging in pure exploration, persistent selection from set-valued
oracles, pure exploration under known or unknown constraints, and low-switch
or safety-preserving transitions. The exact question was whether prior work
already studies a unique declaration whose sampling domain is disconnected by
a fitted model trained on every retained response.

## Ownership Map

| Prior work | What it owns | Why it does not fully subsume N69 |
|---|---|---|
| Degenne and Koolen (NeurIPS 2019) | Set-valued oracle weights, the nonconvex averaging trap for multiple correct answers, C-tracking analysis, and Sticky Track-and-Stop | Its single-answer oracle set is convex because optimization remains over the full simplex. N69 breaks that premise with a reader-induced nonconvex sampling domain. |
| Poiani, Bernasconi, and Celli (ICLR 2026 oral) | Non-asymptotic analysis of Track-and-Stop and Sticky Track-and-Stop | It strengthens the finite-time ownership of existing sticky methods; it does not impose a terminal fitted-reader release obligation. |
| Poiani, Bernasconi, and Celli (2025) | Sticky-Sequence Track-and-Stop for infinite answer spaces and convergent answer selection | Persistence is in answer space. N69 has one declaration and persistence over reader-viable allocation components. |
| Carlsson et al. (AISTATS 2024); Das and Basu (AISTATS 2026) | Known and unknown linear constraints, constrained allocation, C-tracking, and adaptive stopping | Their feasible policy sets are linear/convex and do not arise from fitting a complete-record reader. |
| Wan et al. (2026) | Sequential decision-focused design, final downstream-model risk, and stopping | It optimizes one final model. N69 couples that fitted object to a separate fixed-confidence declaration and forbids deleting any atomic response. |
| Jin et al. (NeurIPS 2024) | Asymptotically optimal best-arm identification with few batches/policy switches | Batching limits adaptivity but does not guard a nonconvex terminal reader after retained-history transitions. |
| Cai and Kandasamy (2025) | Best-arm identification with separately queryable performance and feasibility tests | Feasibility belongs to candidate arms and can be tested separately; it is not the risk of a reader fitted on the common record. |

## Surviving Claim

The standard single-answer convexity argument fails after restricting sampling
weights to a reader-induced nonconvex viable set. Consequently, valid global
oracles for the same unique declaration can lie in disconnected components and
their cumulative average can be reader-unsafe. A component-persistent policy
adapts sticky selection to this new source of nonconvexity, while a direct
full-record release guard handles old samples that cannot be removed during a
component transition.

This is a structural extension and release rule, not novelty for stickiness,
GLR stopping, C-tracking, confidence regions, batching, constrained bandits, or
decision-focused acquisition.

## Remaining Technical Boundaries

1. The general algorithm assumes access to safe rational component oracles; it
   does not solve global nonconvex reader optimization efficiently.
2. Pathwise safety holds only at release and only when deployment risk is
   directly evaluable from the retained record.
3. The general stochastic-reader result is an achievability bound. A matching
   N68 lower bound requires count-deterministic reader risk or a separate
   lower-bound argument.
4. The experiments are a local two-environment ridge witness, not prevalence
   evidence or a practical benchmark.

## Verdict

No exact prior collision was found for the unique-answer, fitted-reader,
no-deletion release-guard combination. The algorithmic novelty is credible
only under that complete conjunction. Any broader claim that N69 introduces
sticky tracking or solves general nonconvex constrained pure exploration would
be false.
