# Submission proof audit

Date: 2026-07-24

## Decision

The two required proof audits pass after one assumption repair to conditional
component achievability. No unresolved mathematical objection remains within
the manuscript's stated scope.

## Free-disposal characterization

Claim: for every retained ledger and complete added record, attainable-profile
dominance-region nesting is equivalent to weak improvement for every
coordinatewise nondecreasing, extended-valued release objective.

Audit:

1. Forward direction: every profile attainable from the old ledger is
   coordinatewise dominated by a profile attainable from the augmented
   ledger. Monotonicity of the objective and infimization over old policies
   give the value inequality.
2. Reverse direction: if nesting fails, choose
   `b` in the old dominance region but outside the new one. The threshold
   functional `1{z not <= b}` is coordinatewise nondecreasing, has old value
   zero and new value one, and therefore separates the histories.
3. Extended-valued hard constraints are covered because the proof uses only
   coordinatewise monotonicity; no continuity, compactness, or attainment is
   required.
4. The policy lift is sufficient rather than claimed necessary. Under split
   use, ignoring the added diagnostic field and assigning zero reader weight
   to its correction reproduces the old continuation profile.

Status: pass.

## Completion characterization

Claim: divisible append-only KL completion equals the first terminal mass with
a nonempty feasibility set; feasibility is monotone, convex components permit
bisection, finite unions permit componentwise minimization, robust divisible
solutions have bounded integer overhead, and a candidate-conditioned stopping
rule obeys the corresponding expected-size lower bound.

Audit:

1. Old-count retention is exactly `T p >= n q`; the KL requirement is exactly
   `T I_theta(p) >= L`. Minimizing the larger of the two required masses gives
   the displayed completion envelope.
2. A point feasible at mass `T` remains feasible at every larger mass because
   all allocation coordinates and KL coefficients are nonnegative.
3. At fixed mass the constraints are affine in `p`; intersecting them with a
   convex supplied component is a convex feasibility problem. Feasibility over
   a finite union is equivalent to feasibility in at least one labelled
   component.
4. Balanced rounding changes every coordinate by less than one. The three
   explicit lower bounds respectively preserve retained counts, absorb the
   worst KL rounding loss, and keep the rounded allocation inside the reader
   margin.
5. For the stochastic lower bound, the size-weighted mean terminal allocation
   remains in a convex component. Predictable Wald sampling converts expected
   action counts into expected log likelihood, so expected terminal size
   satisfies both deterministic completion inequalities.

Status: pass.

## Component-achievability repair

The pre-audit wording supplied an arbitrary labelled reader-safe component,
but the eventual-residence proof used a stronger fact: a small safe
neighborhood of the target block must remain inside the same labelled
component. Risk margin and local Lipschitzness alone imply local safety, not
membership in an arbitrary supplied subset.

Repair:

- the achievability theorem now requires each cached set to be the connected
  component of the reader-safe set containing its target block;
- the required Lipschitz object is stated explicitly as the population risk
  map `q -> G_theta(w_theta(q))`;
- the supplement proves that every sufficiently close allocation is joined to
  the target by a line segment below the risk threshold and therefore belongs
  to that connected component;
- the general completion theorem remains valid for arbitrary supplied compact
  components and is unchanged.

This narrows only the conditional achievability theorem to the assumption its
proof already needs. It does not change the free-disposal reversal, completion
algorithm, numerical results, or title-level claim.

Status: repaired and pass.

## Scope audit

The manuscript consistently states that:

- component descriptions, executable blocks, and release certificates are
  supplied rather than discovered generically;
- KL completion is exact in the divisible-mass relaxation;
- component persistence gives a conditional limsup upper bound, not an
  unconditional matching equality;
- pathwise release safety requires an exact certificate;
- the fixed-confidence reversal is existential and is not a prevalence claim.

Status: pass.

## Public-task admission

No N77 clinical task is admitted to the main paper or supplement. BMT remains
an internal access/identifiability audit. The other public tasks each miss a
title-level condition and would consume scarce body space to explain that
limitation. The paper therefore remains a clean theory paper rather than a
patchwork empirical validation.
