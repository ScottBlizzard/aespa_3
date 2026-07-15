from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import ceil, floor
from time import perf_counter
from typing import Callable, Hashable, Mapping, Sequence

import numpy as np

from active_search_ens import ens_candidate_scores


FEASIBLE_STATUSES = frozenset({"FEASIBLE", "OPTIMAL", "WITNESS_REUSE"})


@dataclass(frozen=True)
class CompletionResult:
    status: str
    witness: tuple[int, ...] | None
    verified: bool
    wall_time: float
    branches: int = 0
    conflicts: int = 0
    backend: str = ""


@dataclass(frozen=True)
class KCenterResult:
    status: str
    radius: float | None
    witness: tuple[int, ...] | None
    solver_results: tuple[CompletionResult, ...]


@dataclass(frozen=True)
class CompletionSelectionStep:
    step: int
    candidate: int
    score: float
    source: str
    witness: tuple[int, ...]
    solver_calls: int
    status_counts: tuple[tuple[str, int], ...]
    solver_wall_time: float
    solver_branches: int
    solver_conflicts: int


@dataclass(frozen=True)
class CompletionPreservingTrajectory:
    order: tuple[int, ...]
    steps: tuple[CompletionSelectionStep, ...]
    initial_witness: tuple[int, ...]
    final_witness: tuple[int, ...]


CompletionSolver = Callable[[Sequence[int]], CompletionResult]


def _as_bool_coverage(coverage: np.ndarray) -> np.ndarray:
    matrix = np.asarray(coverage, dtype=bool)
    if matrix.ndim != 2 or matrix.shape[1] < 1:
        raise ValueError("coverage must have shape (n_references, n_candidates)")
    return matrix


def _as_groups(groups: Sequence[Hashable], count: int) -> np.ndarray:
    values = np.asarray(groups, dtype=object)
    if values.shape != (count,):
        raise ValueError("groups must have one value per candidate")
    return values


def _normalized_bounds(
    groups: np.ndarray,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
) -> tuple[tuple[Hashable, ...], dict[Hashable, int], dict[Hashable, int]]:
    labels = tuple(dict.fromkeys(groups.tolist()))
    if set(lower) != set(labels) or set(upper) != set(labels):
        raise ValueError("lower and upper bounds must cover every group exactly")
    low = {label: int(lower[label]) for label in labels}
    high = {label: int(upper[label]) for label in labels}
    counts = Counter(groups.tolist())
    for label in labels:
        if low[label] < 0 or high[label] < low[label]:
            raise ValueError(f"invalid bounds for group {label!r}")
        if high[label] > counts[label]:
            raise ValueError(f"upper bound exceeds group size for {label!r}")
    return labels, low, high


def validate_witness(
    witness: Sequence[int],
    coverage: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    required_prefix: Sequence[int] = (),
) -> bool:
    matrix = _as_bool_coverage(coverage)
    group_values = _as_groups(groups, matrix.shape[1])
    labels, low, high = _normalized_bounds(group_values, lower, upper)
    chosen = tuple(int(index) for index in witness)
    prefix = tuple(int(index) for index in required_prefix)
    if len(chosen) != int(budget) or len(set(chosen)) != len(chosen):
        return False
    if any(index < 0 or index >= matrix.shape[1] for index in chosen):
        return False
    if not set(prefix).issubset(chosen):
        return False
    if matrix.shape[0] and not np.all(matrix[:, chosen].any(axis=1)):
        return False
    counts = Counter(group_values[list(chosen)].tolist())
    return all(low[label] <= counts[label] <= high[label] for label in labels)


def quota_bounds(
    groups: Sequence[Hashable], budget: int
) -> tuple[dict[Hashable, int], dict[Hashable, int]]:
    values = np.asarray(groups, dtype=object)
    labels = tuple(dict.fromkeys(values.tolist()))
    if not labels:
        raise ValueError("at least one group is required")
    budget = int(budget)
    if budget < len(labels) or budget > len(values):
        raise ValueError("budget must cover every group and not exceed pool size")
    counts = Counter(values.tolist())
    low_value = max(1, floor(budget / len(labels)) - 1)
    high_value = ceil(budget / len(labels)) + 1
    lower = {label: low_value for label in labels}
    upper = {label: min(counts[label], high_value) for label in labels}
    if sum(lower.values()) > budget or sum(upper.values()) < budget:
        raise ValueError("quota formula is infeasible for these group sizes")
    return lower, upper


def coverage_matrix(
    reference_features: np.ndarray,
    candidate_features: np.ndarray,
    radius: float,
) -> np.ndarray:
    reference = np.asarray(reference_features, dtype=np.float64)
    candidates = np.asarray(candidate_features, dtype=np.float64)
    if reference.ndim != 2 or candidates.ndim != 2:
        raise ValueError("feature matrices must be two dimensional")
    if reference.shape[1] != candidates.shape[1]:
        raise ValueError("reference and candidate dimensions differ")
    if radius < 0:
        raise ValueError("radius must be nonnegative")
    squared = (
        np.sum(reference**2, axis=1)[:, None]
        + np.sum(candidates**2, axis=1)[None, :]
        - 2.0 * reference @ candidates.T
    )
    return np.maximum(squared, 0.0) <= float(radius) ** 2 + 1e-12


def _precheck_prefix(
    prefix: Sequence[int],
    coverage: np.ndarray,
    groups: np.ndarray,
    budget: int,
    labels: Sequence[Hashable],
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
) -> str | None:
    selected = tuple(int(index) for index in prefix)
    count = coverage.shape[1]
    if len(set(selected)) != len(selected):
        raise ValueError("prefix contains duplicate candidates")
    if any(index < 0 or index >= count for index in selected):
        raise ValueError("prefix index is out of range")
    if len(selected) > budget:
        return "INFEASIBLE"
    selected_counts = Counter(groups[list(selected)].tolist())
    available = [index for index in range(count) if index not in set(selected)]
    available_counts = Counter(groups[available].tolist())
    for label in labels:
        if selected_counts[label] > upper[label]:
            return "INFEASIBLE"
        if selected_counts[label] + available_counts[label] < lower[label]:
            return "INFEASIBLE"
    if coverage.shape[0]:
        covered = (
            coverage[:, selected].any(axis=1)
            if selected
            else np.zeros(coverage.shape[0], dtype=bool)
        )
        if available and np.any(
            ~covered & ~coverage[:, available].any(axis=1)
        ):
            return "INFEASIBLE"
        if not available and not np.all(covered):
            return "INFEASIBLE"
    return None


def solve_completion_bruteforce(
    coverage: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    required_prefix: Sequence[int] = (),
) -> CompletionResult:
    started = perf_counter()
    matrix = _as_bool_coverage(coverage)
    group_values = _as_groups(groups, matrix.shape[1])
    labels, low, high = _normalized_bounds(group_values, lower, upper)
    prefix = tuple(int(index) for index in required_prefix)
    precheck = _precheck_prefix(
        prefix, matrix, group_values, int(budget), labels, low, high
    )
    if precheck is not None:
        return CompletionResult(
            precheck, None, False, perf_counter() - started, backend="bruteforce"
        )
    remaining = [index for index in range(matrix.shape[1]) if index not in set(prefix)]
    choose = int(budget) - len(prefix)
    branches = 0
    for extension in combinations(remaining, choose):
        branches += 1
        witness = tuple(sorted(prefix + extension))
        if validate_witness(
            witness, matrix, group_values, budget, low, high, prefix
        ):
            return CompletionResult(
                "OPTIMAL",
                witness,
                True,
                perf_counter() - started,
                branches=branches,
                backend="bruteforce",
            )
    return CompletionResult(
        "INFEASIBLE",
        None,
        False,
        perf_counter() - started,
        branches=branches,
        backend="bruteforce",
    )


def solve_completion_cp_sat(
    coverage: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    required_prefix: Sequence[int] = (),
    time_limit: float = 2.0,
    random_seed: int = 0,
) -> CompletionResult:
    try:
        from ortools.sat.python import cp_model
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError("CP-SAT completion requires ortools") from exc

    started = perf_counter()
    matrix = _as_bool_coverage(coverage)
    group_values = _as_groups(groups, matrix.shape[1])
    labels, low, high = _normalized_bounds(group_values, lower, upper)
    prefix = tuple(int(index) for index in required_prefix)
    precheck = _precheck_prefix(
        prefix, matrix, group_values, int(budget), labels, low, high
    )
    if precheck is not None:
        return CompletionResult(
            precheck, None, False, perf_counter() - started, backend="cp_sat"
        )

    model = cp_model.CpModel()
    variables = [model.NewBoolVar(f"select_{index:04d}") for index in range(matrix.shape[1])]
    model.Add(sum(variables) == int(budget))
    for index in prefix:
        model.Add(variables[index] == 1)
    for label in labels:
        members = [variables[index] for index in np.flatnonzero(group_values == label)]
        model.Add(sum(members) >= low[label])
        model.Add(sum(members) <= high[label])
    for row in matrix:
        members = [variables[index] for index in np.flatnonzero(row)]
        if not members:
            return CompletionResult(
                "INFEASIBLE",
                None,
                False,
                perf_counter() - started,
                backend="cp_sat",
            )
        model.Add(sum(members) >= 1)

    # A deterministic secondary objective makes returned witnesses reproducible.
    model.Minimize(sum((index + 1) * variable for index, variable in enumerate(variables)))
    model.AddDecisionStrategy(
        variables,
        cp_model.CHOOSE_FIRST,
        cp_model.SELECT_MIN_VALUE,
    )
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit)
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = int(random_seed)
    solver.parameters.search_branching = cp_model.FIXED_SEARCH
    status_code = solver.Solve(model)
    status_name = solver.StatusName(status_code).upper()
    if status_name in {"OPTIMAL", "FEASIBLE"}:
        witness = tuple(
            index for index, variable in enumerate(variables) if solver.Value(variable)
        )
        verified = validate_witness(
            witness, matrix, group_values, budget, low, high, prefix
        )
        if not verified:
            raise RuntimeError("CP-SAT returned an invalid completion witness")
    else:
        witness = None
        verified = False
        if status_name not in {"INFEASIBLE", "UNKNOWN", "MODEL_INVALID"}:
            status_name = "UNKNOWN"
    return CompletionResult(
        status=status_name,
        witness=witness,
        verified=verified,
        wall_time=perf_counter() - started,
        branches=int(solver.NumBranches()),
        conflicts=int(solver.NumConflicts()),
        backend="cp_sat",
    )


def solve_completion(
    coverage: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    required_prefix: Sequence[int] = (),
    backend: str = "cp_sat",
    time_limit: float = 2.0,
    random_seed: int = 0,
) -> CompletionResult:
    if backend == "cp_sat":
        return solve_completion_cp_sat(
            coverage,
            groups,
            budget,
            lower,
            upper,
            required_prefix,
            time_limit,
            random_seed,
        )
    if backend == "bruteforce":
        return solve_completion_bruteforce(
            coverage, groups, budget, lower, upper, required_prefix
        )
    raise ValueError(f"unknown completion backend: {backend}")


def exact_group_kcenter(
    candidate_features: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    reference_features: np.ndarray | None = None,
    backend: str = "cp_sat",
    time_limit: float = 10.0,
    random_seed: int = 0,
) -> KCenterResult:
    candidates = np.asarray(candidate_features, dtype=np.float64)
    references = candidates if reference_features is None else np.asarray(
        reference_features, dtype=np.float64
    )
    if candidates.ndim != 2 or references.ndim != 2:
        raise ValueError("feature matrices must be two dimensional")
    if candidates.shape[1] != references.shape[1]:
        raise ValueError("reference and candidate dimensions differ")
    squared = (
        np.sum(references**2, axis=1)[:, None]
        + np.sum(candidates**2, axis=1)[None, :]
        - 2.0 * references @ candidates.T
    )
    distances = np.sqrt(np.maximum(squared, 0.0))
    radii = np.unique(distances.ravel())
    low_index = 0
    high_index = len(radii) - 1
    best: CompletionResult | None = None
    history: list[CompletionResult] = []
    while low_index <= high_index:
        middle = (low_index + high_index) // 2
        matrix = distances <= radii[middle] + 1e-12
        result = solve_completion(
            matrix,
            groups,
            budget,
            lower,
            upper,
            backend=backend,
            time_limit=time_limit,
            random_seed=random_seed,
        )
        history.append(result)
        if result.status in FEASIBLE_STATUSES:
            best = result
            high_index = middle - 1
        elif result.status == "INFEASIBLE":
            low_index = middle + 1
        else:
            return KCenterResult("UNKNOWN", None, None, tuple(history))
    if best is None:
        return KCenterResult("INFEASIBLE", None, None, tuple(history))
    radius = float(radii[low_index])
    final_matrix = distances <= radius + 1e-12
    if best.witness is None or not validate_witness(
        best.witness, final_matrix, groups, budget, lower, upper
    ):
        best = solve_completion(
            final_matrix,
            groups,
            budget,
            lower,
            upper,
            backend=backend,
            time_limit=time_limit,
            random_seed=random_seed,
        )
        history.append(best)
    if best.status not in FEASIBLE_STATUSES or best.witness is None:
        return KCenterResult("UNKNOWN", None, None, tuple(history))
    return KCenterResult("OPTIMAL", radius, best.witness, tuple(history))


def completion_preserving_ens_order(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    pool_search_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    coverage: np.ndarray,
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    initial_witness: Sequence[int],
    neighbors: int = 25,
    prior: float = 1.0,
    backend: str = "cp_sat",
    time_limit: float = 2.0,
    random_seed: int = 0,
    completion_solver: CompletionSolver | None = None,
) -> CompletionPreservingTrajectory:
    matrix = _as_bool_coverage(coverage)
    pool_features = np.asarray(pool_search_features, dtype=np.float64)
    pool_labels = np.asarray(pool_failure_labels, dtype=int)
    development_features = np.asarray(
        development_search_features, dtype=np.float64
    )
    development_labels = np.asarray(development_failure_labels, dtype=int)
    if pool_features.shape[0] != matrix.shape[1]:
        raise ValueError("pool feature and coverage candidate counts differ")
    if pool_labels.shape != (len(pool_features),):
        raise ValueError("pool labels must have one value per candidate")
    if development_labels.shape != (len(development_features),):
        raise ValueError("development labels must have one value per example")
    budget = int(budget)
    witness = tuple(sorted(int(index) for index in initial_witness))
    if not validate_witness(
        witness, matrix, groups, budget, lower, upper
    ):
        raise ValueError("initial_witness is not terminally feasible")

    mean = development_features.mean(axis=0, keepdims=True)
    scale = development_features.std(axis=0, keepdims=True) + 1e-8
    labeled_features = (development_features - mean) / scale
    normalized_pool = (pool_features - mean) / scale
    labeled_labels = development_labels.copy()
    remaining = list(range(len(pool_features)))
    selected: list[int] = []
    steps: list[CompletionSelectionStep] = []

    def run_solver(prefix: Sequence[int]) -> CompletionResult:
        if completion_solver is not None:
            return completion_solver(prefix)
        return solve_completion(
            matrix,
            groups,
            budget,
            lower,
            upper,
            required_prefix=prefix,
            backend=backend,
            time_limit=time_limit,
            random_seed=random_seed,
        )

    for step in range(budget):
        candidates, scores = ens_candidate_scores(
            labeled_features,
            labeled_labels,
            normalized_pool,
            remaining,
            budget - step,
            candidate_limit=0,
            neighbors=neighbors,
            prior=prior,
        )
        ranked_positions = sorted(
            range(len(candidates)),
            key=lambda position: (
                -float(scores[position])
                if np.isfinite(scores[position])
                else np.inf,
                int(candidates[position]),
            ),
        )
        counts: Counter[str] = Counter()
        solver_calls = 0
        solver_wall_time = 0.0
        solver_branches = 0
        solver_conflicts = 0
        chosen: int | None = None
        chosen_score = float("nan")
        source = ""
        next_witness: tuple[int, ...] | None = None
        witness_set = set(witness)
        for position in ranked_positions:
            candidate = int(candidates[position])
            candidate_score = float(scores[position])
            if candidate in witness_set:
                counts["WITNESS_REUSE"] += 1
                chosen = candidate
                chosen_score = candidate_score
                source = "witness_reuse"
                next_witness = witness
                break
            result = run_solver(selected + [candidate])
            solver_calls += 1
            solver_wall_time += result.wall_time
            solver_branches += result.branches
            solver_conflicts += result.conflicts
            counts[result.status] += 1
            if (
                result.status in FEASIBLE_STATUSES
                and result.verified
                and result.witness is not None
            ):
                if not validate_witness(
                    result.witness,
                    matrix,
                    groups,
                    budget,
                    lower,
                    upper,
                    selected + [candidate],
                ):
                    raise RuntimeError("completion solver supplied an invalid witness")
                chosen = candidate
                chosen_score = candidate_score
                source = "completion_oracle"
                next_witness = tuple(sorted(result.witness))
                break
        if chosen is None or next_witness is None:
            raise RuntimeError("no admissible candidate despite a retained witness")
        selected.append(chosen)
        remaining.remove(chosen)
        witness = next_witness
        if not set(selected).issubset(witness):
            raise RuntimeError("stored witness does not contain the accepted prefix")
        labeled_features = np.vstack([labeled_features, normalized_pool[chosen]])
        # This is the only read of a pool label in the selection loop.
        labeled_labels = np.append(labeled_labels, pool_labels[chosen])
        steps.append(
            CompletionSelectionStep(
                step=step + 1,
                candidate=chosen,
                score=chosen_score,
                source=source,
                witness=witness,
                solver_calls=solver_calls,
                status_counts=tuple(sorted(counts.items())),
                solver_wall_time=solver_wall_time,
                solver_branches=solver_branches,
                solver_conflicts=solver_conflicts,
            )
        )

    if set(selected) != set(witness):
        raise RuntimeError("terminal prefix differs from its size-B witness")
    return CompletionPreservingTrajectory(
        order=tuple(selected),
        steps=tuple(steps),
        initial_witness=tuple(sorted(initial_witness)),
        final_witness=witness,
    )
