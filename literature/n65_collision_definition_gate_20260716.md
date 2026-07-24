# N65 Collision and Definition Gate

Date: 2026-07-16

Decision: `CONTINUE_THEORY_EXPLORATION_NO_FRESH_DATA`

## Executive Decision

The broad route remains alive, but not under the identity proposed in the GPT
Pro response. Three ingredients are already occupied:

1. multiple acceptable answers and information-directed non-answerability;
2. adaptive selection whose action set differs from its answer set; and
3. probing that irrevocably commits an observed item to the chosen set.

The candidate contribution must therefore be the interaction that is specific
to this project: every expensive response earns failure-discovery utility and
is simultaneously forced into a declared downstream correction reader. The
resulting terminal reader risk is history- and learner-dependent, generally
nonmonotone, and may make the most informative query impossible to complete.

The name used in this gate is **forced-reuse budget tax**. The first exact
construction passes: with bounded outcomes and an intercept-only least-squares
reader, split use succeeds with two queries while forced reuse needs
`ceil(2/sqrt(rho))` queries to meet reader-risk tolerance `rho`. The additive
tax diverges as `rho` approaches zero. This justifies continued theory work;
it does not yet justify a new manuscript claim or fresh confirmation data.

## 1. Claims Deleted by the Collision Audit

The following claims are not available:

- "the first framework with multiple reader-safe acceptable sets";
- "the first algorithm to abstain when no answer is currently valid";
- "the first information-directed method for a set-valued answer";
- "the first setting where queries and final answers differ";
- "the first adaptive selection problem where an observed item is retained";
- "the first work showing active samples can fail to transfer to a consumer";
- "the first integration of active testing and active learning under one label
  budget";
- "the first acquisition objective aligned to downstream prediction"; and
- "the first derivation of data acquisition from terminal loss."

These deletions are substantive. A method assembled from acceptance sets,
information gain, a risk constraint, and abstention would be an application of
known ingredients unless a new coupling theorem changes the decision geometry.

## 2. Closest-Work Matrix

| Work | Established object | Direct overlap | Residual difference required here |
|---|---|---|---|
| Wang and You, 2026 | Multiple correct answers, non-answerable estimates, answer-wise acceptance sets, restricted GLR, pitfall detection, information-directed ENDS | Most of GPT Pro's compatibility/abstention language | Queries themselves must enter a learned terminal reader and can destroy every completion |
| Degenne and Koolen, 2019 | Multiple-answer pure-exploration lower bound and matching asymptotic algorithm | Set-valued correctness and characteristic time | Sampling evidence is not a disposable channel; it changes terminal reader risk |
| Jourdan et al., 2021 | Combinatorial pure exploration with answer sets different from action sets | General action/answer geometry | The realized query history is itself the terminal training set |
| Gupta and Nagarajan, 2013 | Stochastic probing with commitment and inner/outer feasibility constraints | Observe-and-commit decisions | Utility is not a known monotone weight: it contains fitted-reader risk from the complete labeled history |
| Golovin and Krause, 2011 | Adaptive set selection where selecting an item reveals its state | Query set equals selected adaptive set | Discovery and correction are antagonistic; terminal risk can be nonmonotone and learner-dependent |
| Tomanek and Morik, 2011 | Learner-specific reusability of actively selected training samples | Selector/consumer mismatch | Need a theorem, budget price, and viable sequential policy rather than another empirical transfer observation |
| Naghshvar and Javidi, 2013 | Active sequential hypothesis-testing rates and asymptotically optimal policies | KL-rate allocation and sequential likelihood-ratio tracking | The feasibility constraint must arise from forced terminal reader training, not an ordinary sensing objective |
| Nitinawarat and Veeravalli, 2014 | Controlled sensing with non-uniform action costs and decision-risk constraints | Cost-aware information allocation | Exogenous linear costs are occupied; the residual is a history-level learner-induced terminal cost |
| Hsu and Wang, 2025 | Optimal error-exponent region under families of expected action-selection budget constraints | Constrained action-mixture tradeoffs | N65 may only claim the forced-reader origin and cancellation geometry of its feasible region, not constrained exponent optimization itself |
| Bickford Smith et al., 2023 | EPIG targets information about downstream predictions | Prediction-oriented acquisition | Terminal hard viability and simultaneous environment identification must change the formal rate |
| Huang et al., 2026 | Terminal losses induce Bayesian data-acquisition objectives | Loss-driven acquisition and terminal decision quality | N65 must retain complete-record forced reuse and the exact identification tax, not generic downstream-loss alignment |
| Kleinegesse and Gutmann, 2021 | Bayesian design for model discrimination, parameter estimation, joint MD/PE, and future prediction | Multi-goal experiment design | One atomic response must antagonistically affect identification and a mandatory fitted reader |
| Yu et al., 2023 | Active testing while learning under one label budget | Shared labels and integrated feedback | Their target is unbiased test risk plus learning, not failure yield versus terminal correction risk |
| Xu et al., 2024 | Active anytime-valid risk control | Adaptive labels with a risk certificate | Certificate concerns prediction sets, not a refitted correction reader trained on every discovered failure |

Local PDFs and metadata are in `papers/n65/`; previously collected neighboring
work remains in `papers/n59/`, `papers/n60/`, and `papers/pdfs/`.

## 3. Correct Formal Object

### 3.1 Environment and history

Let `I={1,...,n}` be a finite audit pool and `m` an unknown environment in a
class `M`. Querying item `i` produces a response `Y_i` and failure reward `F_i`.
Under environment `m`, their conditional law may depend on the observed history.

At round `t`, the history is

```text
H_t = ((i_1,Y_{i_1},F_{i_1}), ..., (i_t,Y_{i_t},F_{i_t})),
Q_t = {i_1,...,i_t}.
```

The queried set is irrevocable: the policy cannot remove an element from
`Q_t`. This is not itself a novelty claim; it fixes the operational constraint.

### 3.2 Discovery must be policy-level

For an adaptive policy `pi`, discovery is

```text
D_m(pi,B) = E_m^pi[ sum_{t=1}^B F_{i_t} ].
```

This replaces the fixed-set expression `sum_i p_m(i)`. The latter is valid only
for a nonadaptive set under the corresponding marginal model and can be wrong
when the selected set depends on earlier outcomes or family-level latent state.

### 3.3 Correction risk must be history-level

Let `A` be the declared correction algorithm. Given a labeled training subset
`T` of the query history, it returns `g_{H_T}=A(H_T)`. Its deployment risk is

```text
R_m^A(H_t,T)
  = E_m[ ell(g_{H_T}, Z_deploy) | H_t ].
```

Thus reader risk is not a deterministic set function `R_m(S)` unless outcomes
are deterministic or the definition integrates over training outcomes. N65
uses the realized-history definition. The deterministic two-world construction
is a special case in which no additional integration is needed.

### 3.4 Forced and split use

Two operational regimes define the comparison:

```text
forced reuse: T_B = Q_B;
split use:    T_B = tau(H_B) subseteq Q_B,
              while discovery is still credited on all Q_B.
```

The split comparator may keep every response as audit evidence while enforcing
a data firewall before correction. It is not allowed extra labels.

For thresholds `(d,rho)`, a terminal history is acceptable in environment `m`
when

```text
sum_{t=1}^B F_{i_t} >= d
and
R_m^A(H_B,T_B) <= rho.
```

### 3.5 Forced-reuse budget tax

For confidence `1-delta`, define

```text
B_forced^*(d,rho,delta)
  = min { B : exists pi, inf_m P_m^pi(acceptable) >= 1-delta },

B_split^*(d,rho,delta)
  = the same minimum when tau(H_B) subseteq Q_B is permitted,

Tax_A(d,rho,delta)
  = B_forced^* - B_split^*.
```

A multiplicative ratio can be reported when `B_split^*>0`, but the additive
tax maps directly to additional expensive intervention responses.

## 4. Terminal Viability

Let `M(h)` be the environments still consistent with history `h`. In the exact
finite robust model, define `K_b(h)=1` when a policy with at most `b` additional
queries can guarantee an acceptable terminal history for every environment in
`M(h)` and every outcome branch with positive probability.

The Bellman recursion is

```text
K_b(h) = 1,                                      if h is commonly acceptable;
K_0(h) = 0,                                      otherwise;
K_b(h) = max_i min_{y in supp(Y_i | h)}
         K_{b-1}(h union {(i,y)}),               otherwise.
```

An action is viability preserving only if every possible observation branch
has value one. Information gain is optimized **after** this filter. If the
current history is not acceptable and no viability-preserving action exists,
the correct decision is abstention with the failed branches as a witness.

This ordering differs from adding a reader-risk penalty to an information or
failure score. A weighted sum can knowingly enter a prefix from which no valid
terminal reader exists.

## 5. First Separation Theorem

### Proposition N65.1 (bounded forced-reuse budget tax)

For every reader-risk tolerance `0<rho<1`, there is a two-environment audit
problem with responses in `{-1,+1}`, discovery threshold one, and a standard
intercept-only least-squares correction reader such that

```text
B_split^*(1,rho,0)  = 2,
B_forced^*(1,rho,0) = ceil(2/sqrt(rho)),
Tax_A(1,rho,0)      = ceil(2/sqrt(rho)) - 2.
```

Consequently, the additive forced-reuse tax is unbounded as `rho -> 0` despite
bounded responses and exact environment identification after one query.

### Construction

The environments have deployment targets `theta_m in {+1,-1}`. The diagnostic
item is the only discovery, has response `-theta_m`, and therefore reveals the
environment. There are sufficiently many distinct positive and negative
completion items. An environment-matched completion has response `theta_m`; a
mismatched completion has response `-theta_m`. The reader predicts the mean of
all responses in its training set.

### Proof

Split use queries the diagnostic, observes `m`, then queries one matched
completion. Discovery equals one and training only on the completion gives
zero reader risk, so budget two suffices. Budget one cannot both include the
mandatory discovery and attain risk below one, proving split optimality.

Forced reuse must contain the diagnostic. With total budget `B`, its best
possible remaining choices are `B-1` matched completions. The fitted mean is

```text
[-theta_m + (B-1) theta_m] / B
  = (1-2/B) theta_m,
```

so squared deployment risk is exactly `4/B^2`. Any mismatched completion moves
the mean farther from `theta_m` and cannot improve risk. Therefore risk is at
most `rho` exactly when `B >= 2/sqrt(rho)`, proving the result.

### Executable verification

`src/irrevocable_dual_use.py` exhaustively solves every finite policy tree and
returns a common terminal certificate or an abstention witness. The generated
N65 report verifies:

| `rho` | Split minimum | Forced minimum | Tax |
|---:|---:|---:|---:|
| 0.50 | 2 | 3 | 1 |
| 0.25 | 2 | 4 | 2 |
| 0.16 | 2 | 5 | 3 |
| 0.10 | 2 | 7 | 5 |

All exact checks match the closed form. At `rho=0.5`, the diagnostic is the
only root action that preserves terminal viability with budget three; no root
action is viable under forced reuse with budget two.

## 6. What This Adds Beyond N61/N62

N61 proves an arbitrary same-budget discovery--correction risk gap for a fixed
standard ridge reader. N62 explains that gap through reader-relevant deployment
directions. Proposition N65.1 adds three different elements:

1. an unknown environment that must be identified adaptively;
2. an explicit comparison between forced and separable uses of the same labels;
3. a minimal-budget law, rather than another same-budget risk gap.

It remains an existence result for a named standard reader. It is not a
learner-independent impossibility theorem.

## 7. Generality Route Without Shrinking the Paper

The mean-reader witness should remain a lower-bound example, not the paper
identity. The next mathematical object is a reader's **reuse-contamination
modulus**. For a harmful discovery history `H` and `k` reader-aligned completion
responses `C_k`, define schematically

```text
Omega_A(k)
  = sup_m [ R_m^A(H union C_k, H union C_k)
            - R_m^A(H union C_k, C_k) ].
```

This measures the terminal risk caused only by forcing discovery responses into
the reader. Its inverse determines how much completion budget is needed to
dilute forced reuse. The target theory package is:

- an exact modulus for affine/ridge readers without a shared-eigenbasis
  assumption;
- an upper bound for strongly convex regularized ERM from parameter stability;
- a matching lower-bound family showing when the stability rate is tight;
- a misspecification term that separates reader instability from environment
  uncertainty.

Strong convexity can make one-point parameter influence decay as `O(1/k)`.
Smooth excess risk may then decay quadratically near a well-specified optimum,
whereas a general Lipschitz risk gives only a linear rate. These are theorem
targets, not established results in N65.

## 8. Safe Information Target

For two environments, standard pure exploration accumulates KL information
over any legal query policy. Here the relevant class must also preserve
terminal extendibility. Define a viability-restricted information value

```text
I_B^viable(m0,m1)
  = sup over viability-preserving pi
    E_m0^pi[ sum_t KL(P_m0(Y_it | H_t), P_m1(Y_it | H_t)) ].
```

The next high-ceiling theorem should exhibit a strict gap

```text
I_B^viable(m0,m1) < I_B^unconstrained(m0,m1),
```

including instances where unconstrained identification is easy but every
informative query destroys terminal completion. A noisy version is required so
the result is not an artifact of deterministic infinite KL. A matching upper
bound must interleave identification and reader-aligned completion; it cannot
add an identification budget to a completion budget because the identification
responses remain in the terminal reader.

## 9. Algorithm Identity

The constructive algorithm, provisionally **V-CARA**, is subordinate to the
new problem rather than the main novelty claim:

1. maintain an environment confidence set using only legal history;
2. test whether the current history has a common reader certificate;
3. remove any query with an outcome branch outside the viability kernel;
4. among surviving queries, maximize worst-case environment separation;
5. use predicted failure yield only as a preregistered tie-break;
6. accept with the reader certificate, or abstain with the nonviable branches.

The exact finite solver implements steps 2, 3, and 6 for deterministic small
instances. It is exponential and is a theorem/counterexample tool, not the
practical algorithm. A publishable implementation needs either a structured
dynamic program, a mixed-integer viability oracle, or a conservative tractable
relaxation with a proved one-sided certificate.

## 10. Gates

| Gate | Status | Pass condition |
|---|---|---|
| G0 definition repair | PASS | Risk is history-dependent; adaptive discovery is policy-level; forced and split regimes are explicit |
| G1 exact separation | PASS | Closed-form budget tax matches exhaustive policy trees |
| G2 collision audit | PASS FOR KNOWN CLAIMS | ENDS, multiple-answer pure exploration, stochastic probing, adaptive selection, sample reusability, and cost-aware controlled sensing are explicit opponents |
| G3 reader-class theorem | PASS, BORROWED STABILITY | Strongly convex RERM has tight `1/B` general and `1/B^2` aligned reader-risk gaps; stability itself is not new |
| G4 viable-information theorem | PASS, TWO-ENVIRONMENT SCOPE | Finite-KL strict gap, matching sequential characteristic time, finite reader certificate, and nonadditive reader complementarity |
| G5 retrospective attainability | FAIL FOR METHOD CLAIM | Same-budget noninferiority is 46.1% overall, but the locked query-time shift certificate accepts 0/76 cells |
| G6 prospective experiment | BLOCKED | Opens only after G3--G5 and a frozen algorithm pass |

## 11. Reviewer Red Team

1. **"Why not simply exclude failures from correction?"** Split use is the
   correct comparator. A positive method paper must explain when forced reuse is
   operationally required or show how to allocate a shared label budget between
   evidence and correction without post-hoc leakage.
2. **"This is stochastic probing with a strange objective."** Irrevocability
   cannot be claimed. The defense must be a theorem showing that fitted-reader
   risk creates a different viability/information law, not terminology.
3. **"The diagnostic is constructed to poison the reader."** The general
   modulus and retrospective cache analysis must show the mechanism beyond one
   symmetric example.
4. **"The reader is too weak."** The paper identity must be reader-agnostic,
   with at least two rigorous instances and multiple empirical readers.
5. **"The environment class is invented after observing failures."** It must be
   declared from calibration-only evidence and frozen before confirmation.
6. **"Uniform reader-risk certification is impossible at this sample size."**
   Do not claim a universal UCB. Use a theorem-backed reader class or abstain.
7. **"The exact algorithm is exponential."** State this explicitly and derive
   a structured or one-sided practical relaxation before method claims.

## 12. Immediate Work Order

1. Stop the V-CARA practical-method claim: its locked natural certificate is
   vacuous on the viewed VAR/ResComp cells.
2. Retain the DUAL-ID theory route: forced-reuse tax, reader-class contamination
   bounds, and viability-restricted characteristic time.
3. Test whether the learner-induced viability set remains non-additive for a
   multi-parameter ridge reader; a reduction to fixed exogenous action costs is
   not enough for a highest-ceiling claim.
4. Treat the viewed N58 budget curves as mechanism evidence only. No response,
   sealed fold, or N54 label may be opened.
5. Do not create a fresh N65 reserve or server run unless a new prospective
   certificate first passes a viewed-cache kill test with locked coverage and
   nonvacuous acceptance.

## 13. Stop Rules

Stop the broad method reset and retain the current N64 paper if any of the
following holds:

- the contamination modulus reduces to a standard stability bound with no new
  lower/upper coupling result;
- the noisy viable-information value is identical to ordinary pure exploration
  after a direct reduction;
- all computable viability relaxations abstain on most `B>=40` cached cells;
- split use dominates forced reuse so strongly that no operational reason for
  forced reuse remains; or
- a closer paper already proves the same reader-conditioned commitment tax.

The third stop rule has fired: the locked maximum-shift certificate abstains on
all 76 viewed cells. Therefore the CARA method identity is stopped. The
viable-information lower and matching upper bounds survive, so the only active
high-ceiling branch is a DUAL-ID theory identity. Do not add another weighted
acquisition heuristic.
