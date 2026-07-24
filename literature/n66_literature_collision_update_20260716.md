# N66 Direct-Collision Literature Update

Date: 2026-07-16

Decision: `PASS_NOVELTY_BOUNDARY_WITH_NARROW_SCOPE`

## Question

Does prior work already study adaptive observations that are reused to train a
downstream object, making mandatory paired-response reuse only a renaming?

## Newly checked direct neighbors

| Work | What it already owns | Remaining distinction |
|---|---|---|
| [Zang et al., ICML 2025](https://proceedings.mlr.press/v267/zang25a.html) | Selects a data source adaptively and updates one robust learner from the collected sample; proves minimax regret. | No separate fixed-confidence latent-environment declaration and no terminal constraint induced by a second predeclared reader. |
| [Liu et al., 2023](https://arxiv.org/abs/2305.06584) | Acquires labels for contextual linear optimization using downstream SPO loss and fits the downstream model on those labels. | One downstream decision objective replaces, rather than coexists with, a second identification obligation on every atomic response. |
| [Wan et al., 2026](https://arxiv.org/abs/2602.05340) | Decision-focused sequential design aligns acquisition and stopping with a downstream linear decision rule. | No exact fixed-confidence identification characteristic time under mandatory entry into another fitted reader. |
| [Nie et al., AISTATS 2018](https://proceedings.mlr.press/v84/nie18a.html) | Proves systematic bias in adaptively collected sample means and proposes selective-inference correction. | Owns adaptive-data bias, but not the dual-obligation feasible information rate or reader-induced action-mixture geometry. |

## Consequence

The paper must not claim novelty for any of the following:

- training a model on adaptively collected samples;
- choosing labels according to downstream prediction or decision loss;
- decision-aware stopping or improved downstream label complexity;
- bias caused by adaptive data collection.

The surviving package remains indivisible:

1. every atomic response must support a separate fixed-confidence identifier and
   one predeclared fitted reader;
2. the reader induces the admissible information mixtures;
3. the inverse viable-information rate is the exact asymptotic characteristic
   time in the named bounded paired family; and
4. a strongly convex reader can induce a nonconvex feasible set.

The first three items together are the central novelty claim. The fourth is the
geometry extension. None should be advertised independently as a new field of
active learning.

## Local archive

All four PDFs are stored in `papers/n65/`. The local manifest contains byte
counts and SHA-256 digests; all 16 entries in that directory were revalidated
after this update.
