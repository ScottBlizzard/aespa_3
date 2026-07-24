# N74 Ledger-Conditioned Release Completion: Collision Audit

Date: 2026-07-16

Decision: `OPEN_N74_ONLY_AS_LEDGER_CONDITIONED_RELEASE_COMPLETION`

## Candidate Object

Start with `n` immutable retained records having empirical action allocation
`q`. For a supplied reader-safe component `C`, a terminal allocation `p in C`
must retain all old action counts and must carry diagnostic information at
least `L`. N74 studies the joint completion envelope

```text
T*(n,q,C,L) = inf_{p in C} max{n / beta(q,p), L / I_theta(p)}.
```

The first term is N72's append-only feasibility requirement; the second is the
diagnostic evidence requirement. Component choice minimizes this joint envelope,
not either term alone.

## Direct Ownership

| Source | It owns | It does not establish |
|---|---|---|
| Blanchard, Lee, and Scott (JMLR 2010); Zhu et al. (ICML 2023) | Minimum mixture proportions, residual decomposition, and modern mixture-proportion estimation. | A completion rule coupling an immutable experimental ledger to a reader-safe component and a sequential diagnostic boundary. |
| Degenne and Koolen (NeurIPS 2019) | Multiple-answer characteristic time and Sticky Track-and-Stop. It selects an answer by arbitrary total order and explicitly notes possible lower-order effects. | A reader-induced single-declaration component choice or a formula for retained-history release completion. |
| Poiani, Bernasconi, and Celli (ICLR 2026) | Non-asymptotic Sticky Track-and-Stop. It identifies strategic answer selection beyond a total order as an open finite-confidence direction. | The retained-ledger feasibility term, fitted-reader release obligation, or the information/debt crossover. |
| Poiani, Bernasconi, and Celli (2025) | Convergent answer sequences; in one finite-answer case it chooses the closest feasible answer to the previous answer in answer space. | Distance or completion in empirical action-allocation space, immutable old responses, or reader components for one declaration. |
| Wang and You (2026) | Answer-wise nomination, pitfall detection, and cost-aware IDS under multiple/non-answerable estimates. | Append-only dilution cost or a release-safe fitted-reader component. Their cost is attached to measurements. |
| Kanarios, Zhang, and Ying (RLC 2024) | Best-arm identification with heterogeneous per-arm sampling costs. | History-dependent cost induced by retaining old records; N74's cost is zero for no new record and changes with `q`. |
| Mwai, Malekipirbazari, and Johansson (2024/2025) | Constraints on how often actions switch and batched tracking under that constraint. | The number of records needed to dilute an old allocation into a safe component. A pure residual append can have one action switch but arbitrarily large N74 cost. |
| Classical design augmentation | Keeping an initial design fixed and adding runs to improve a chosen design criterion. | The specific minimum-mixture feasibility identity joined to a diagnostic stopping boundary and disconnected reader-safe release components. |

## Surviving Novelty

The strongest defensible statement is:

> Under mandatory response reuse, the fastest asymptotic reader-safe component
> need not minimize the time to the next valid release. The retained ledger
> creates a finite-history feasibility term. Joining that term with diagnostic
> information yields an exact completion envelope and a boundary-dependent
> component selector.

This is counterintuitive but scoped. It predicts a reversal: a nearby,
less-informative component wins at moderate evidence boundaries, while a distant,
more-informative component wins after a calculable crossover.

## Forbidden Claims

- no new generic distance or mixture-proportion coefficient;
- no new generic sticky, Track-and-Stop, C-tracking, or answer-selection principle;
- no generic optimal-design augmentation theorem;
- no generic switching-cost or cost-aware BAI claim;
- no stochastic equality from the deterministic KL-completion envelope;
- no claim that components, their diagnostic rates, or a valid release
  certificate are learned automatically.

## Evidence Rule

N74 can enter the paper only if:

1. the exact completion formula is proved with the old-count and information
   constraints visible in the same statement;
2. the ridge witness exhibits the preregistered component reversal;
3. information-only and debt-only selectors each fail on opposite sides of the
   crossover;
4. a cached completion-aware selector matches the lower envelope without any
   unsafe or misaligned release; and
5. the paper keeps N72 as supporting geometry rather than title-level novelty.

