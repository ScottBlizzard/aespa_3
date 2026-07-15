from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np


@dataclass(frozen=True)
class SeparationPoint:
    name: str
    false_claim: int
    coordinate: int | None
    target: float


def finite_separation_pool(budget: int, scale: float) -> list[SeparationPoint]:
    if budget < 1:
        raise ValueError("budget must be positive")
    if scale <= 0:
        raise ValueError("scale must be positive")
    failures = [SeparationPoint(f"f_{j}", 1, None, 0.0) for j in range(budget)]
    representatives = [
        SeparationPoint(f"r_{j}", 0, j, scale) for j in range(budget)
    ]
    return failures + representatives


def discovery_utility(selection: Iterable[SeparationPoint]) -> int:
    return sum(point.false_claim for point in selection)


def lookup_risk(selection: Sequence[SeparationPoint], budget: int, scale: float) -> float:
    observed = {point.coordinate: point.target for point in selection if point.coordinate is not None}
    errors = [(observed.get(j, 0.0) - scale) ** 2 for j in range(budget)]
    return float(np.mean(errors))


def enumerate_discovery_optima(budget: int, scale: float) -> list[tuple[SeparationPoint, ...]]:
    pool = finite_separation_pool(budget, scale)
    selections = list(itertools.combinations(pool, budget))
    best = max(discovery_utility(selection) for selection in selections)
    return [selection for selection in selections if discovery_utility(selection) == best]
