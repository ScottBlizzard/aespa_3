# N75 Immutable-Data Antimonotonicity Theory

Date: 2026-07-16

Status: `THEORY_FROZEN_BEFORE_EXECUTABLE_AUDIT`

## 1. Integer completion

Let `c in N_0^K` be retained action counts, `n=1^T c>0`, and let
`d in R_+^K` be per-record diagnostic KL information for one fixed candidate.
For an evidence boundary `L` and reader-safe terminal set `C subset Delta_K`,
define

```text
A_Z(c,C,L)
  = inf {1^T x:
         x in N_0^K,
         (c+x)/(n+1^T x) in C,
         d^T(c+x) >= L}.
```

The value is infinity when no integer continuation exists. This is the exact
integer counterpart of N74's divisible completion cost.

## 2. Free-disposal monotonicity

If the terminal allocation is unrestricted, then for every action `a`,

```text
A_Z(c+e_a, Delta_K, L) <= A_Z(c, Delta_K, L).
```

Proof: any continuation feasible from `c` remains feasible from `c+e_a`
because `d_a>=0` and there is no terminal reader restriction. The same argument
holds under split use when the new record may remain in the identifier but its
paired correction may be excluded from reader training.

This is the count-level free-disposal property behind the ordinary intuition
that trusted history cannot increase the number of future diagnostic samples.

## 3. Unbounded mandatory-reuse failure

Fix any integers `r>=1` and `M>=1`. There are two actions with equal normalized
diagnostic information

```text
d_1=d_2=1,
```

an evidence boundary `L=1+r`, and a uniformly strongly convex declared reader
whose reader-safe set is

```text
C = [0,a] union [1-a,1],
a = 1/(r+M+2),
```

such that, for action-1 fraction `p`,

```text
A_Z((0,1), C, L) = r,
A_Z((1,1), C, L) = r+M.
```

Thus one additional action-1 record carries one full unit of diagnostic
information yet increases the remaining mandatory-reuse completion cost by
exactly `M`.

### Reader realization

Let action 1 carry deterministic correction target `Z=1` and action 2 carry
`Z=0`. Declare the scalar least-squares reader

```text
F(w;p) = 0.5 * {p(w-1)^2 + (1-p)w^2}.
```

Its Hessian is exactly one and its unique population minimizer is `w(p)=p`.
Use continuous deployment risk

```text
G(w) = w^2(1-w)^2
```

and threshold `rho = a^2(1-a)^2`. Since `0<a<1/2`, the reader-safe set is
exactly `[0,a] union [1-a,1]`.

### Count proof

Starting from `c=(0,1)`, at least `r` records are required by evidence, and
adding `r` action-2 records stays at fraction zero, so the first equality holds.

After the immutable action-1 record, the counts are `(1,1)`. For any `s` new
records, the smallest possible action-1 fraction is `1/(2+s)` and the largest is
`(1+s)/(2+s)`. With `D=r+M+2`, entering either `[0,1/D]` or
`[1-1/D,1]` requires `s>=D-2=r+M`. Both bounds are attained by adding only
action 2 or only action 1, respectively. The evidence requirement needs only
`r-1` additions, so reader alignment dominates and the second equality follows.

Under split use, the new action-1 correction may be excluded while its
diagnostic field supplies one evidence unit. The remaining completion cost is
therefore `r-1`, preserving free-disposal monotonicity.

## 4. Frozen ridge instance

Use the N74 ridge components

```text
C_left  = [0, 0.01498702351307586],
C_right = [0.9720403353534008, 1]
```

and equal positive diagnostic information `d` for both actions. Start from one
action-2 record and set `L=2d`.

Before another record arrives, exactly one action-2 addition meets evidence and
stays in `C_left`:

```text
A_Z((0,1), C_left union C_right, 2d) = 1.
```

After one action-1 record arrives, evidence is already exactly `2d`, but the
allocation is `1/2`, which is reader-unsafe. The exact component-entry counts
are

```text
left  = ceil(1/a - 2) = 65,
right = ceil((2b-1)/(1-b)) = 34.
```

Therefore

```text
A_Z((1,1), C_left union C_right, 2d) = 34,
```

an increase of 33 remaining records. Split use needs zero additions because the
new diagnostic field closes the evidence gap while its correction field may be
masked.

## 5. Interpretation

The theorem is not about corrupted, biased, or distribution-shifted history.
The new record is diagnostically interchangeable with every other record. Its
negative marginal release value comes entirely from mandatory use of its paired
correction by the declared reader. Consequently no fixed nonnegative
observation cost captures the effect: the same action can help evidence while
creating a history- and component-dependent terminal burden.

## 6. Scope

- Exactness is count-level and deterministic.
- The unbounded construction varies the reader threshold with `M`; it is a
  family statement, not a fixed-instance divergence.
- The frozen ridge result is one exact fixed-instance witness.
- No claim is made about generalization error, data quality, or the prevalence
  of harmful retained records.
- No stochastic expected-stopping equality or new tracking theorem is claimed.

