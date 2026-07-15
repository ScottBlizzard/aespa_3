from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Any, Hashable, Mapping, Sequence

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


@dataclass(frozen=True)
class FiniteConditionClass:
    candidate_squared: np.ndarray
    reference_max_squared: np.ndarray
    base: float
    hypothesis_count: int

    @property
    def difference_count(self) -> int:
        return int(self.candidate_squared.shape[0])

    @property
    def candidate_count(self) -> int:
        return int(self.candidate_squared.shape[1])

    def condition_number(self, indices: Sequence[int]) -> float:
        selected = np.asarray(tuple(int(index) for index in indices), dtype=int)
        if not len(selected) or len(set(selected.tolist())) != len(selected):
            raise ValueError("condition number requires a nonempty set")
        if np.any(selected < 0) or np.any(selected >= self.candidate_count):
            raise ValueError("selected index is outside the candidate pool")
        denominator = self.base + self.candidate_squared[:, selected].mean(axis=1)
        return float(np.max(self.reference_max_squared / denominator))


@dataclass(frozen=True)
class SelectionResult:
    indices: tuple[int, ...]
    objective: float
    solver_status: int
    solver_message: str
    mip_gap: float
    mip_node_count: int
    condition_number: float | None


@dataclass(frozen=True)
class ConditionOptimum:
    lower_bound: float
    upper_bound: float
    selection: SelectionResult
    iterations: int


def finite_condition_class_from_predictions(
    candidate_predictions: np.ndarray,
    reference_predictions: np.ndarray,
    *,
    base: float = 0.05,
    zero_tolerance: float = 1e-12,
) -> FiniteConditionClass:
    candidate = np.asarray(candidate_predictions, dtype=np.float64)
    reference = np.asarray(reference_predictions, dtype=np.float64)
    if candidate.ndim != 2 or reference.ndim != 2:
        raise ValueError("prediction matrices must be two dimensional")
    if candidate.shape[0] != reference.shape[0] or candidate.shape[0] < 2:
        raise ValueError("at least two aligned hypotheses are required")
    if candidate.shape[1] < 1 or reference.shape[1] < 1:
        raise ValueError("candidate and reference predictions must be nonempty")
    if not np.all(np.isfinite(candidate)) or not np.all(np.isfinite(reference)):
        raise ValueError("prediction matrices must be finite")
    if not np.isfinite(base) or base <= 0.0:
        raise ValueError("base functional must be positive and finite")

    candidate_rows: list[np.ndarray] = []
    reference_maxima: list[float] = []
    for first, second in combinations(range(candidate.shape[0]), 2):
        reference_difference = reference[first] - reference[second]
        scale = float(np.sqrt(np.mean(reference_difference**2)))
        if scale <= float(zero_tolerance):
            continue
        candidate_difference = (candidate[first] - candidate[second]) / scale
        normalized_reference = reference_difference / scale
        candidate_rows.append(candidate_difference**2)
        reference_maxima.append(float(np.max(normalized_reference**2)))
    if not candidate_rows:
        raise ValueError("all hypotheses are identical on the reference set")
    candidate_squared = np.vstack(candidate_rows)
    reference_max_squared = np.asarray(reference_maxima, dtype=np.float64)
    return FiniteConditionClass(
        candidate_squared=candidate_squared,
        reference_max_squared=reference_max_squared,
        base=float(base),
        hypothesis_count=int(candidate.shape[0]),
    )


def _group_constraints(
    groups: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
) -> tuple[list[np.ndarray], list[float], list[float]]:
    values = np.asarray(groups, dtype=object)
    labels = tuple(dict.fromkeys(values.tolist()))
    if set(lower) != set(labels) or set(upper) != set(labels):
        raise ValueError("quota keys must exactly match candidate groups")
    rows: list[np.ndarray] = []
    lows: list[float] = []
    highs: list[float] = []
    for label in labels:
        low = int(lower[label])
        high = int(upper[label])
        count = int(np.sum(values == label))
        if not 0 <= low <= high <= count:
            raise ValueError("invalid group quota")
        rows.append((values == label).astype(np.float64))
        lows.append(float(low))
        highs.append(float(high))
    return rows, lows, highs


def _constraints(
    budget: int,
    groups: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    condition_class: FiniteConditionClass | None,
    max_condition: float | None,
    objective_floor: tuple[np.ndarray, float] | None = None,
) -> LinearConstraint:
    count = len(groups)
    rows = [np.ones(count, dtype=np.float64)]
    lows = [float(budget)]
    highs = [float(budget)]
    group_rows, group_lows, group_highs = _group_constraints(groups, lower, upper)
    rows.extend(group_rows)
    lows.extend(group_lows)
    highs.extend(group_highs)
    if condition_class is not None:
        if condition_class.candidate_count != count:
            raise ValueError("condition class and candidate groups are misaligned")
        if max_condition is None or not np.isfinite(max_condition) or max_condition <= 0:
            raise ValueError("a positive condition threshold is required")
        required = float(budget) * (
            condition_class.reference_max_squared / float(max_condition)
            - condition_class.base
        )
        for row, threshold in zip(condition_class.candidate_squared, required):
            if threshold > 0.0:
                rows.append(np.asarray(row, dtype=np.float64))
                lows.append(float(threshold))
                highs.append(np.inf)
    elif max_condition is not None:
        raise ValueError("condition threshold supplied without a condition class")
    if objective_floor is not None:
        objective, floor = objective_floor
        rows.append(np.asarray(objective, dtype=np.float64))
        lows.append(float(floor))
        highs.append(np.inf)
    return LinearConstraint(np.vstack(rows), np.asarray(lows), np.asarray(highs))


def _run_milp(
    cost: np.ndarray,
    constraints: LinearConstraint,
    *,
    mip_relative_gap: float,
    time_limit: float,
) -> Any:
    count = len(cost)
    return milp(
        np.asarray(cost, dtype=np.float64),
        integrality=np.ones(count, dtype=int),
        bounds=Bounds(np.zeros(count), np.ones(count)),
        constraints=constraints,
        options={
            "disp": False,
            "mip_rel_gap": float(mip_relative_gap),
            "time_limit": float(time_limit),
            "presolve": True,
        },
    )


def solve_subset_milp(
    objective: np.ndarray,
    budget: int,
    groups: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    *,
    condition_class: FiniteConditionClass | None = None,
    max_condition: float | None = None,
    maximize: bool = True,
    deterministic_tie_break: bool = True,
    mip_relative_gap: float = 1e-8,
    time_limit: float = 60.0,
    allow_infeasible: bool = False,
) -> SelectionResult | None:
    values = np.asarray(objective, dtype=np.float64)
    if values.shape != (len(groups),) or not np.all(np.isfinite(values)):
        raise ValueError("objective must be finite and aligned with candidates")
    budget = int(budget)
    if not 1 <= budget <= len(values):
        raise ValueError("budget is outside the candidate pool")
    constraints = _constraints(
        budget, groups, lower, upper, condition_class, max_condition
    )
    primary_cost = -values if maximize else values
    result = _run_milp(
        primary_cost,
        constraints,
        mip_relative_gap=mip_relative_gap,
        time_limit=time_limit,
    )
    if int(result.status) == 2 and allow_infeasible:
        return None
    if int(result.status) != 0 or result.x is None:
        raise RuntimeError(f"MILP failed with status {result.status}: {result.message}")
    primary_indices = tuple(np.flatnonzero(np.asarray(result.x) >= 0.5).tolist())
    primary_value = float(values[list(primary_indices)].sum())

    chosen_result = result
    chosen_indices = primary_indices
    if deterministic_tie_break:
        tolerance = max(1e-9, 1e-9 * abs(primary_value))
        floor = primary_value - tolerance if maximize else -primary_value - tolerance
        floor_objective = values if maximize else -values
        tie_constraints = _constraints(
            budget,
            groups,
            lower,
            upper,
            condition_class,
            max_condition,
            objective_floor=(floor_objective, floor),
        )
        tie_cost = np.arange(1, len(values) + 1, dtype=np.float64)
        tied = _run_milp(
            tie_cost,
            tie_constraints,
            mip_relative_gap=mip_relative_gap,
            time_limit=time_limit,
        )
        if int(tied.status) != 0 or tied.x is None:
            raise RuntimeError(
                f"tie-break MILP failed with status {tied.status}: {tied.message}"
            )
        chosen_result = tied
        chosen_indices = tuple(np.flatnonzero(np.asarray(tied.x) >= 0.5).tolist())

    if len(chosen_indices) != budget:
        raise RuntimeError("MILP returned a set with the wrong cardinality")
    condition = (
        condition_class.condition_number(chosen_indices)
        if condition_class is not None
        else None
    )
    return SelectionResult(
        indices=chosen_indices,
        objective=float(values[list(chosen_indices)].sum()),
        solver_status=int(chosen_result.status),
        solver_message=str(chosen_result.message),
        mip_gap=float(getattr(chosen_result, "mip_gap", 0.0)),
        mip_node_count=int(getattr(chosen_result, "mip_node_count", 0)),
        condition_number=condition,
    )


def minimize_condition_number(
    condition_class: FiniteConditionClass,
    budget: int,
    groups: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    *,
    relative_width: float = 1e-4,
    mip_relative_gap: float = 1e-8,
    time_limit: float = 60.0,
    max_iterations: int = 80,
) -> ConditionOptimum:
    if not 0.0 < relative_width < 1.0:
        raise ValueError("relative bracket width must lie in (0,1)")
    seed = solve_subset_milp(
        np.zeros(condition_class.candidate_count),
        budget,
        groups,
        lower,
        upper,
        deterministic_tie_break=True,
        mip_relative_gap=mip_relative_gap,
        time_limit=time_limit,
    )
    if seed is None:
        raise RuntimeError("quota-constrained problem is unexpectedly infeasible")
    high = condition_class.condition_number(seed.indices)
    low = float(
        np.max(
            condition_class.reference_max_squared
            / (
                condition_class.base
                + np.max(condition_class.candidate_squared, axis=1)
            )
        )
    )
    low = min(low, high)
    best = seed
    iterations = 0
    while iterations < int(max_iterations):
        if (high - low) / max(1.0, abs(high)) <= relative_width:
            break
        middle = 0.5 * (low + high)
        feasible = solve_subset_milp(
            np.zeros(condition_class.candidate_count),
            budget,
            groups,
            lower,
            upper,
            condition_class=condition_class,
            max_condition=middle,
            deterministic_tie_break=False,
            mip_relative_gap=mip_relative_gap,
            time_limit=time_limit,
            allow_infeasible=True,
        )
        if feasible is None:
            low = middle
        else:
            high = middle
            best = feasible
        iterations += 1
    best_condition = condition_class.condition_number(best.indices)
    high = max(high, best_condition)
    selection = SelectionResult(
        indices=best.indices,
        objective=best.objective,
        solver_status=best.solver_status,
        solver_message=best.solver_message,
        mip_gap=best.mip_gap,
        mip_node_count=best.mip_node_count,
        condition_number=best_condition,
    )
    return ConditionOptimum(
        lower_bound=float(low),
        upper_bound=float(high),
        selection=selection,
        iterations=iterations,
    )


def validate_selection(
    selection: Sequence[int],
    budget: int,
    groups: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    *,
    condition_class: FiniteConditionClass | None = None,
    max_condition: float | None = None,
    tolerance: float = 1e-7,
) -> None:
    indices = tuple(int(index) for index in selection)
    if len(indices) != int(budget) or len(set(indices)) != len(indices):
        raise ValueError("selection cardinality or uniqueness check failed")
    if min(indices) < 0 or max(indices) >= len(groups):
        raise ValueError("selection index is outside the candidate pool")
    values = np.asarray(groups, dtype=object)
    for label in lower:
        count = int(np.sum(values[list(indices)] == label))
        if not int(lower[label]) <= count <= int(upper[label]):
            raise ValueError("selection violates a group quota")
    if condition_class is not None:
        if max_condition is None:
            raise ValueError("missing condition threshold")
        observed = condition_class.condition_number(indices)
        if observed > float(max_condition) + float(tolerance) * max(
            1.0, abs(float(max_condition))
        ):
            raise ValueError("selection violates the F-condition threshold")


def uniform_score_regret_bound(budget: int, uniform_error: float) -> float:
    if int(budget) < 0 or not np.isfinite(uniform_error) or uniform_error < 0:
        raise ValueError("budget and score error must be nonnegative")
    return float(2.0 * int(budget) * float(uniform_error))
