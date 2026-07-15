# N59 Joint Testing--Learning Sources

These papers close two novelty loopholes exposed after N58/N59A.

Yu et al. already integrate active testing, active learning, unbiased risk
estimation, and feedback under one annotation budget. Wang et al. already use
previously observed test correctness and neighborhood context to prioritize
failure-revealing test inputs. Neither paper studies paired intervention claims,
rare-failure discovery counts, or a terminal shared-affine information witness,
but N59 cannot claim that testing labels used for learning or contextual failure
prioritization are new ideas.

The remaining candidate is narrower: maintain a complete size-B design witness
that certifies the declared correction feature map after every adaptive query,
and permit a witness exchange only when it is non-worse under both a frozen
development score and the queried-history score. All ingredients require direct
ablation and no novelty claim is valid before fresh-family success.
