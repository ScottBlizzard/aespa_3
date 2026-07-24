# N72 Append-Only Transition Debt: Collision Audit

Date: 2026-07-16

Status: `OWNERSHIP_FIXED_BEFORE_FORMAL_N72_RUN`

## Candidate Object

For a retained allocation `q` and selected viable component `C`, N72 uses

```text
beta(q,C) = sup_{p in C} min_{a:q_a>0} p_a/q_a,
D(q,C) = 1/beta(q,C) - 1.
```

After `n` retained records, `n D(q,C)` is the real-valued lower bound on the
number of appended records needed to reach `C`. For an optimizing `p`, the
residual mixture is `(p-beta q)/(1-beta)`.

## Direct Ownership

### Minimum mixture proportion

Blanchard, Lee, and Scott (JMLR 2010), Proposition 5, define the unique minimum
novelty proportion by

```text
min {alpha in [0,1]: P_X=(1-alpha)P_0+alpha Q}
```

over probability distributions `Q`. This directly owns the generic mixture
decomposition coefficient. N72 must cite this result and cannot rename the
coefficient as a novel distance.

### Mixture-proportion estimation

Zhu et al. (ICML 2023) study mixture-proportion estimation beyond the standard
irreducibility condition and give a resampling meta-algorithm. N72 does not
estimate an unknown coefficient from samples and cannot claim generic MPE
novelty.

### Safe reachability

Turchetta, Berkenkamp, and Krause (NeurIPS 2016) formalize safely reachable and
safely returnable sets in finite MDPs. N72 cannot claim the general idea that a
safe target may have a constrained transition path.

## Surviving Scoped Contribution

The non-colliding statement combines four restrictions absent from the generic
objects above:

1. Every queried response must remain in the final reader fit.
2. The state variable is the retained empirical action allocation.
3. Transitions are append-only dilution operations, with no deletion or
   negative mass.
4. The target is one selected connected component of a fitted reader's viable
   allocation set.

Under those restrictions, the classical mixture coefficient has a direct
operational unit: unavoidable new records per retained record. The resulting
debt is directional, may be infinite, and is not a lower bound for a policy
free to choose any viable component.

## Manuscript Rule

If N72 passes, the paper may state an exact append-only transition proposition
and add component alignment to the release guard. It must say in the same
paragraph that the underlying minimum mixture decomposition is classical. It
must not claim a new generic distance, safe-exploration framework, MPE method,
or optimizer.

If N72 fails any preregistered gate, the proposition remains a derivation note
and the empirical result is not integrated.

## Verified Local Sources

- `papers/n72/blanchard_lee_scott_novelty_2010.pdf`: 37 pages; Proposition 5
  was text-verified on PDF page 12.
- `papers/n72/zhu_et_al_mpe_2023.pdf`: 21 pages; title and abstract verified.
- `papers/n72/turchetta_et_al_safe_exploration_2016.pdf`: 9 pages; title and
  reachability/returnability definitions verified.
