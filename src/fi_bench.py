from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List

import numpy as np


TRAP_NAMES = (
    "common_driver",
    "proxy_variable",
    "delayed_effect",
    "regime_switch",
    "seasonal_confounding",
)


@dataclass(frozen=True)
class Intervention:
    target: int
    outcome: int
    value: float
    time_index: int
    description: str


@dataclass
class TrapInstance:
    trap: str
    seed: int
    observed: np.ndarray
    do_series: np.ndarray
    intervention: Intervention
    horizon: int
    variable_names: List[str]
    metadata: Dict[str, float]

    @property
    def t0(self) -> int:
        return self.intervention.time_index

    @property
    def context(self) -> np.ndarray:
        return self.observed[: self.t0 + 1]

    @property
    def observed_future(self) -> np.ndarray:
        start = self.t0 + 1
        return self.observed[start : start + self.horizon]

    @property
    def do_future(self) -> np.ndarray:
        start = self.t0 + 1
        return self.do_series[start : start + self.horizon]

    @property
    def do_context(self) -> np.ndarray:
        ctx = self.context.copy()
        ctx[-1, self.intervention.target] = self.intervention.value
        return ctx


def generate_instance(
    trap: str,
    seed: int,
    train_length: int = 360,
    horizon: int = 24,
    noise_scale: float = 0.08,
    intervention_scale: float = 1.0,
) -> TrapInstance:
    if trap not in GENERATORS:
        raise ValueError(f"Unknown trap {trap!r}. Expected one of {TRAP_NAMES}.")
    return GENERATORS[trap](seed, train_length, horizon, noise_scale, intervention_scale)


def generate_suite(
    seeds: List[int],
    traps: List[str] | None = None,
    train_length: int = 360,
    horizon: int = 24,
    noise_scale: float = 0.08,
    intervention_scale: float = 1.0,
) -> List[TrapInstance]:
    traps = traps or list(TRAP_NAMES)
    return [
        generate_instance(trap, seed, train_length, horizon, noise_scale, intervention_scale)
        for trap in traps
        for seed in seeds
    ]


def _standardize(x: np.ndarray) -> np.ndarray:
    mean = x.mean(axis=0, keepdims=True)
    std = x.std(axis=0, keepdims=True) + 1e-8
    return (x - mean) / std


def _common_driver(
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
) -> TrapInstance:
    rng = np.random.default_rng(seed)
    total = train_length + horizon + 1
    u = np.zeros(total)
    x = np.zeros(total)
    y = np.zeros(total)
    aux = np.zeros(total)
    eps_u = rng.normal(0, noise_scale, total)
    eps_x = rng.normal(0, noise_scale, total)
    eps_y = rng.normal(0, noise_scale, total)
    eps_aux = rng.normal(0, noise_scale, total)

    for t in range(1, total):
        u[t] = 0.92 * u[t - 1] + eps_u[t]
        x[t] = 1.15 * u[t - 1] + 0.15 * x[t - 1] + eps_x[t]
        y[t] = 1.10 * u[t - 1] + 0.20 * y[t - 1] + eps_y[t]
        aux[t] = 0.6 * y[t - 1] + eps_aux[t]

    observed = _standardize(np.column_stack([x, y, aux, u]))
    do_series = observed.copy()
    t0 = train_length - 1
    value = observed[t0, 0] + 3.0 * intervention_scale
    do_series[t0, 0] = value
    # X is not a parent of Y; paired do future keeps the same Y trajectory.
    intervention = Intervention(0, 1, value, t0, "do(proxy-correlated X high); true effect on Y is zero")
    return TrapInstance(
        "common_driver",
        seed,
        observed,
        do_series,
        intervention,
        horizon,
        ["X_common_effect", "Y_outcome", "Y_lag_proxy", "U_common_driver"],
        {"true_effect_type": 0.0, "intervention_scale": float(intervention_scale)},
    )


def _proxy_variable(
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
) -> TrapInstance:
    rng = np.random.default_rng(seed + 10_000)
    total = train_length + horizon + 1
    c = np.zeros(total)
    y = np.zeros(total)
    proxy = np.zeros(total)
    aux = np.zeros(total)
    eps = rng.normal(0, noise_scale, (total, 4))

    for t in range(1, total):
        c[t] = 0.85 * c[t - 1] + eps[t, 0]
        y[t] = 0.65 * y[t - 1] + 0.95 * c[t - 1] + eps[t, 1]
        proxy[t] = 0.95 * y[t] + eps[t, 2]
        aux[t] = 0.30 * aux[t - 1] + 0.7 * c[t - 1] + eps[t, 3]

    observed = _standardize(np.column_stack([proxy, y, c, aux]))
    do_series = observed.copy()
    t0 = train_length - 1
    value = observed[t0, 0] + 3.0 * intervention_scale
    do_series[t0, 0] = value
    intervention = Intervention(0, 1, value, t0, "do(proxy high); proxy predicts Y but does not cause Y")
    return TrapInstance(
        "proxy_variable",
        seed,
        observed,
        do_series,
        intervention,
        horizon,
        ["P_proxy", "Y_outcome", "C_true_cause", "A_aux"],
        {"true_effect_type": 0.0, "intervention_scale": float(intervention_scale)},
    )


def _delayed_effect(
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
) -> TrapInstance:
    rng = np.random.default_rng(seed + 20_000)
    total = train_length + horizon + 1
    delay = 7
    x = np.zeros(total)
    y = np.zeros(total)
    season = np.sin(np.arange(total) * 2 * np.pi / 24.0)
    aux = np.zeros(total)
    eps = rng.normal(0, noise_scale, (total, 3))

    for t in range(1, total):
        x[t] = 0.75 * x[t - 1] + 0.40 * season[t] + eps[t, 0]
        delayed_x = x[t - delay] if t >= delay else 0.0
        y[t] = 0.55 * y[t - 1] + 0.90 * season[t] + 0.65 * delayed_x + eps[t, 1]
        aux[t] = 0.50 * aux[t - 1] + 0.25 * y[t - 1] + eps[t, 2]

    raw = np.column_stack([x, y, season, aux])
    mean = raw.mean(axis=0, keepdims=True)
    std = raw.std(axis=0, keepdims=True) + 1e-8
    observed = (raw - mean) / std
    do_raw = raw.copy()
    t0 = train_length - 1
    raw_value = raw[t0, 0] + 2.5 * intervention_scale * std[0, 0]
    do_raw[t0, 0] = raw_value
    delta_raw = raw_value - raw[t0, 0]
    for t in range(t0 + 1, total):
        if t == t0 + delay:
            do_raw[t, 1] += 0.65 * delta_raw
        elif t > t0 + delay:
            do_raw[t, 1] = 0.55 * do_raw[t - 1, 1] + 0.90 * season[t] + 0.65 * raw[t - delay, 0] + eps[t, 1]
    do_series = (do_raw - mean) / std
    value = observed[t0, 0] + 2.5 * intervention_scale
    intervention = Intervention(0, 1, value, t0, "do(X high); effect appears after a long lag")
    return TrapInstance(
        "delayed_effect",
        seed,
        observed,
        do_series,
        intervention,
        horizon,
        ["X_delayed_cause", "Y_outcome", "S_season", "A_aux"],
        {"delay": float(delay), "true_effect_type": 1.0, "intervention_scale": float(intervention_scale)},
    )


def _regime_switch(
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
) -> TrapInstance:
    rng = np.random.default_rng(seed + 30_000)
    total = train_length + horizon + 1
    x = np.zeros(total)
    y = np.zeros(total)
    aux = np.zeros(total)
    regime = np.zeros(total)
    eps = rng.normal(0, noise_scale, (total, 3))

    for t in range(1, total):
        x[t] = 0.80 * x[t - 1] + eps[t, 0]
        regime[t] = 0.0
        y[t] = 0.75 * y[t - 1] + 0.35 * x[t - 1] + eps[t, 1]
        aux[t] = 0.3 * aux[t - 1] + eps[t, 2]

    raw = np.column_stack([x, y, aux, regime])
    mean = raw.mean(axis=0, keepdims=True)
    std = raw.std(axis=0, keepdims=True) + 1e-8
    observed = (raw - mean) / std
    do_raw = raw.copy()
    t0 = train_length - 1
    raw_value = raw[t0, 0] + 3.0 * intervention_scale * std[0, 0]
    do_raw[t0, 0] = raw_value
    for t in range(t0 + 1, total):
        do_raw[t, 3] = 1.0
        # The intervention triggers a qualitatively different post-intervention mechanism.
        do_raw[t, 1] = 0.35 * do_raw[t - 1, 1] - 1.10 * do_raw[t - 1, 0] + 1.25 + eps[t, 1]
        do_raw[t, 0] = 0.80 * do_raw[t - 1, 0] + eps[t, 0]
        do_raw[t, 2] = 0.3 * do_raw[t - 1, 2] + eps[t, 2]
    do_series = (do_raw - mean) / std
    value = observed[t0, 0] + 3.0 * intervention_scale
    intervention = Intervention(0, 1, value, t0, "do(X high); intervention triggers unseen regime")
    return TrapInstance(
        "regime_switch",
        seed,
        observed,
        do_series,
        intervention,
        horizon,
        ["X_trigger", "Y_outcome", "A_aux", "R_regime"],
        {"true_effect_type": 1.0, "intervention_scale": float(intervention_scale)},
    )


def _seasonal_confounding(
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
) -> TrapInstance:
    rng = np.random.default_rng(seed + 40_000)
    total = train_length + horizon + 1
    season = np.sin(np.arange(total) * 2 * np.pi / 30.0) + 0.4 * np.cos(np.arange(total) * 2 * np.pi / 7.0)
    x = np.zeros(total)
    y = np.zeros(total)
    aux = np.zeros(total)
    eps = rng.normal(0, noise_scale, (total, 3))

    for t in range(1, total):
        x[t] = 0.30 * x[t - 1] + 1.05 * season[t] + eps[t, 0]
        y[t] = 0.45 * y[t - 1] + 1.10 * season[t] + eps[t, 1]
        aux[t] = 0.5 * aux[t - 1] + 0.2 * y[t - 1] + eps[t, 2]

    observed = _standardize(np.column_stack([x, y, season, aux]))
    do_series = observed.copy()
    t0 = train_length - 1
    value = observed[t0, 0] + 3.0 * intervention_scale
    do_series[t0, 0] = value
    intervention = Intervention(0, 1, value, t0, "do(seasonal treatment proxy high); season drives Y")
    return TrapInstance(
        "seasonal_confounding",
        seed,
        observed,
        do_series,
        intervention,
        horizon,
        ["X_seasonal_treatment", "Y_outcome", "S_season", "A_aux"],
        {"true_effect_type": 0.0, "intervention_scale": float(intervention_scale)},
    )


GENERATORS: Dict[str, Callable[[int, int, int, float, float], TrapInstance]] = {
    "common_driver": _common_driver,
    "proxy_variable": _proxy_variable,
    "delayed_effect": _delayed_effect,
    "regime_switch": _regime_switch,
    "seasonal_confounding": _seasonal_confounding,
}
