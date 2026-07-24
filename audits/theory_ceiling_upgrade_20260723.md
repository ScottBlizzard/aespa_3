# Theory Ceiling Upgrade

Date: 2026-07-23

Status: `COMPLETE`

## Objective

Raise the paper above a narrow synthetic counterexample without broadening its
claims beyond what can be proved. The revision concentrates novelty in two
objects that belong specifically to the mandatory-reuse problem:

1. the attainable release-profile order that governs free disposal;
2. ledger-conditioned completion as a computable finite-history problem.

Standard sensitivity analysis, implicit differentiation, Wald identities, and
balanced rounding are identified as tools rather than independent novelty.

## Main-Paper Changes

### 1. Exact structural theorem

The previous one-way statement, "continuation nesting implies free disposal,"
was replaced by an equivalence:

`dominance-region inclusion <=> free disposal for every monotone release objective`.

The release profile contains expected future work, declaration error, and
reader-unsafety probability in every environment. Policy lifting is now a
checkable sufficient certificate for the exact region condition; split use is
its constructive instance. A threshold objective separates any pair of
histories when dominance inclusion fails.

### 2. Standard reader calculus demoted

Strong-convexity continuity and the implicit derivative remain in the paper for
self-containment, but no longer occupy a numbered main theorem. This prevents a
standard implicit-function argument from being counted beside the actual
contributions.

### 3. Completion upgraded from formula to algorithmic result

For fixed terminal mass `T`, the paper defines

`F_C(T) = {p in C: Tp >= nq and T I_theta(p) >= L}`.

The completion value is the first feasible mass. Feasibility is monotone in
`T`; convex components therefore admit bisection over convex feasibility, and a
finite disconnected safe set is solved by componentwise minimization without
unsafe interpolation.

The supplement proves a robust integer realization. If a divisible terminal
mixture has positive coordinate, reader, and information margins, balanced
rounding preserves every old count, remains in the safe component, meets the KL
boundary, and incurs only constant additive terminal-mass overhead.

### 4. Reviewer-linear ownership

The Introduction now states one chain:

`contract -> exact structural boundary -> exact information price ->
disconnected geometry -> computable finite-history completion ->
certified persistent release`.

The paper explicitly says that component descriptions and release certificates
are supplied. It does not claim component discovery, a generic nonconvex
solver, or an unconditional stochastic equality.

## Proof Audit

### Free-disposal characterization

- Forward direction: every old profile is dominated by an attainable new
  profile, so every coordinatewise nondecreasing objective weakly improves.
- Reverse direction: if a budget `b` belongs to the old dominance region but
  not the new one, `Phi_b(z)=1{z not <= b}` is monotone and gives values zero
  and one, respectively.
- Hard correctness and safety constraints are covered by extended-valued
  monotone objectives.
- Environment-specific expected query counts are retained in the release
  profile; the theorem does not collapse work to one unspecified probability
  law.

### Completion computation

- `Tp >= nq` is exactly append-only retention in divisible mass.
- `T I_theta(p) >= L` is exactly the deterministic KL requirement.
- Both inequalities remain true as `T` increases, proving monotonicity.
- Their intersection with convex `C` is convex for fixed `T`.
- Feasibility over a finite union is equivalent to feasibility in one labelled
  component, giving the componentwise minimum.

### Integer realization

- Balanced rounding gives integer counts summing to `T` with coordinate error
  below one.
- `T-T0 >= 1/p_min` supplies one unit of retention slack per coordinate.
- `T-T0 >= ||d||_1/I_theta(p)` absorbs worst-case KL rounding loss.
- `T >= 1/gamma` keeps the rounded allocation inside the reader-safe
  `l_infinity` neighborhood.
- The result is conditional on positive margins and is not claimed for a
  boundary optimizer without perturbation.

## Claim-Evidence Map

| Claim | Main evidence | Supplement evidence | Status |
|---|---|---|---|
| Universal monotone-objective free disposal has an exact structural boundary | Theorem 1 | Full threshold-separation proof | Supported |
| Mandatory reuse has an exact asymptotic information price | Theorem 2 and Figure 2 | Stopped lower bound and matching construction | Supported |
| Diagnostic KL alone does not determine reader viability | Two-world construction and ridge witness | Reader sensitivity derivation | Supported |
| Completion is computable on supplied convex components | Theorem 3 and Algorithm 1 | Monotone-feasibility proof | Supported |
| Robust divisible solutions admit executable integer blocks | Theorem 3 | Explicit balanced-rounding bound | Supported |
| One trusted record can increase remaining work | Proposition 1 and Table 2 | Arbitrary-count and expected-query proofs | Supported |
| Persistent certified release is conditionally first-order achievable | Theorem 4 | Complete block-test proof | Supported |

## Experiment Decision

No new synthetic experiment is justified. Existing N66--N76 evidence already
checks the exact price, oracle-averaging failure, component crossover, arbitrary
count increase, expected-query reversal, and certificate safety.

The only additional experiment with a plausible score impact is a real
application-grounded contract case study. It is recorded conditionally in
`NEXT_STEPS.md` and must be admitted only when a public workflow genuinely
enforces atomic paired-response reuse. A generic constrained-learning benchmark
would dilute the paper and is excluded.

## Layout Decision

The stronger main text remains seven body pages without reducing font size or
changing margins. References begins on page 8. The supplement expands from
seven to nine pages to carry the exact characterization and rounding proofs.
All figures and tables remain unchanged and aligned with the revised claims.

## Verification

```text
PASS_N66_MANUSCRIPT_AUDIT
PASS_N67_MANUSCRIPT_AUDIT
PASS_N74_MANUSCRIPT_AUDIT
PASS_N75_MANUSCRIPT_AUDIT
PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY_AUDIT
PASS_THEORY_CEILING_UPGRADE_AUDIT
202 passed, 5 skipped
```

Both LaTeX logs contain zero overfull, underfull, warning, undefined-reference,
or error messages. Final PNG renders are in
`analysis/qa_theory_ceiling_upgrade_20260723/`.
