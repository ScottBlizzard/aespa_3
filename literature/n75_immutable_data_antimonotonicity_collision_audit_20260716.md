# N75 Immutable-Data Antimonotonicity: Collision Audit

Date: 2026-07-16

Decision: `KILL_GENERIC_ATTAINABILITY; OPEN_IMMUTABLE_DATA_ANTIMONOTONICITY`

## Trigger

The N74 strict review proposed a general solver/rounding theorem for
ledger-conditioned completion. A direct literature search found that this is
not a defensible standalone novelty direction. The stronger surviving question
is whether the usual monotone value of trusted historical data survives when
the same record must also enter a terminal reader.

## Direct ownership

| Source | It owns | Consequence for N75 |
|---|---|---|
| Agrawal, Juneja, Shanmugam, and Suggala (2023) | Fixed-confidence best-arm identification with trusted same-instance offline counts; a count/KL lower-bound program; a matching batched Track-and-Stop algorithm; nested-bisection computation. Their analysis explicitly shows offline samples reduce required online sampling. | N75 cannot claim that joining historical action counts and diagnostic evidence, solving the resulting program, or tracking its optimizer is generically new. |
| Yang, Tan, and Cheung (UAI 2025) | Best-arm identification with possibly biased historical data; harmful history can increase sample complexity if naively used, and their method may discard misleading history. | N75 cannot claim that historical data has never been shown harmful. The surviving contrast is trusted, equally informative data that is harmful solely because reader exclusion is forbidden. |
| Garivier and Kaufmann (2016); Degenne and Koolen (2019) | Track-and-Stop, allocation tracking, and sticky selection. | No novelty claim for tracking or caching an allocation. |
| Carlsson et al. (2024); Das and Basu (2026) | Pure exploration with known or unknown linear allocation constraints. | No novelty claim for constrained information allocation in convex geometry. |
| Kiefer (1961); Pukelsheim and Rieder (1992); Filova and Harman (2020) | Approximate versus exact designs and asymptotically efficient integer realization. | No novelty claim for generic rounding of a real-valued design. |
| Min, Chen, and Karbasi (UAI 2021) | More training data can hurt adversarially robust generalization. | The broad slogan `more data can hurt` is occupied. N75 must name the release-sample-complexity and no-disposal mechanism. |

The three newly inspected PDFs are stored under `papers/n75/` with source URLs
and SHA-256 hashes.

## Surviving object

For old integer action counts `c`, nonnegative diagnostic information vector
`d`, evidence boundary `L`, and a supplied reader-safe terminal set `C`, define
the exact integer added-record completion cost

```text
A_Z(c,C,L)
  = min 1^T x
    s.t. x in N_0^K,
         (c+x)/1^T(c+x) in C,
         d^T(c+x) >= L.
```

With free disposal, or with `C` equal to the full simplex, adding a trusted
record cannot increase the remaining cost. Under mandatory reader reuse this
monotonicity can fail:

```text
A_Z(c + e_a, C, L) > A_Z(c, C, L)
```

even when `d_a` equals the information carried by every other action. The gap
can be arbitrarily large over a family of uniformly strongly convex declared
readers with two disconnected safe components.

## Existing-ridge witness

Use the already frozen ridge reader and equal diagnostic channels. Start with
one action-2 record and set the evidence boundary to two records' KL. Before an
action-1 record arrives, one additional action-2 record completes the release.
After that fully informative action-1 record arrives, the diagnostic boundary is
already met, but the retained reader allocation is the unsafe midpoint. Exact
integer completion needs either:

- 65 action-2 additions to enter the left component; or
- 34 action-1 additions to enter the right component.

Thus the remaining mandatory-reuse cost changes from `1` to `34`, while split
use changes it from `1` to `0` by excluding only the new correction field.

## Why this survives the closest papers

Agrawal et al. have no terminal fitted-reader set, so old samples only add
information and their online-sample requirement is monotone nonincreasing.
Yang et al. allow an algorithm to discard misleading historical information;
the N75 record is from the same diagnostic law and is not misleading, but its
paired correction cannot be discarded. Constrained BAI restricts allowed
actions or convex allocations; N75's failure comes from an immutable record
moving the cumulative terminal reader across disconnected components.

## Forbidden claims

- no claim that this is the first result where more data hurts any ML metric;
- no claim that trusted offline data is harmful in ordinary BAI;
- no generic offline-online BAI, tracking, bisection, or rounding novelty;
- no claim that every immutable record is harmful;
- no prevalence claim for disconnected reader-safe sets;
- no stochastic expected-stopping equality from the count-level theorem;
- no fresh-label experiment or benchmark for N75.

## Admission gate

N75 may enter the manuscript only if:

1. free-disposal monotonicity and mandatory-reuse failure appear in the same
   theorem;
2. the unbounded construction uses a unique fitted reader for every allocation
   and equal positive diagnostic information across actions;
3. the frozen ridge numbers `1`, `34`, and `33` are independently reconstructed;
4. Agrawal et al. are cited as the direct offline-online predecessor; and
5. the text says `remaining records to the next valid release`, not generic
   statistical value or generalization error.

