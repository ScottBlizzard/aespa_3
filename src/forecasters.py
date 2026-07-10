from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Protocol

import numpy as np


class Forecaster(Protocol):
    name: str

    def fit(self, series: np.ndarray) -> "Forecaster":
        ...

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        ...


def make_lagged_xy(series: np.ndarray, lag: int) -> tuple[np.ndarray, np.ndarray]:
    xs: List[np.ndarray] = []
    ys: List[np.ndarray] = []
    for t in range(lag, len(series)):
        xs.append(series[t - lag : t].reshape(-1))
        ys.append(series[t])
    return np.asarray(xs), np.asarray(ys)


@dataclass
class PersistenceForecaster:
    name: str = "persistence"

    def fit(self, series: np.ndarray) -> "PersistenceForecaster":
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        return np.repeat(context[-1:, :], horizon, axis=0)


@dataclass
class RidgeVARForecaster:
    lag: int = 8
    ridge: float = 1e-3
    name: str = "ridge_var_lag8"

    def fit(self, series: np.ndarray) -> "RidgeVARForecaster":
        self.dim_ = series.shape[1]
        x, y = make_lagged_xy(series, self.lag)
        x_aug = np.column_stack([x, np.ones(len(x))])
        reg = self.ridge * np.eye(x_aug.shape[1])
        reg[-1, -1] = 0.0
        self.coef_ = np.linalg.solve(x_aug.T @ x_aug + reg, x_aug.T @ y)
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        history = context.copy()
        preds = []
        for _ in range(horizon):
            if len(history) < self.lag:
                pad = np.repeat(history[:1], self.lag - len(history), axis=0)
                window = np.vstack([pad, history])
            else:
                window = history[-self.lag :]
            x = np.concatenate([window.reshape(-1), [1.0]])
            pred = x @ self.coef_
            preds.append(pred)
            history = np.vstack([history, pred])
        return np.asarray(preds)


@dataclass
class MLPForecaster:
    lag: int = 12
    hidden: int = 64
    seed: int = 0
    max_iter: int = 600
    name: str = "mlp_lag12"

    def fit(self, series: np.ndarray) -> "MLPForecaster":
        try:
            from sklearn.neural_network import MLPRegressor
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
        except Exception as exc:  # pragma: no cover - dependency guard
            raise RuntimeError("MLPForecaster requires scikit-learn") from exc

        x, y = make_lagged_xy(series, self.lag)
        self.dim_ = series.shape[1]
        self.model_ = make_pipeline(
            StandardScaler(),
            MLPRegressor(
                hidden_layer_sizes=(self.hidden, self.hidden),
                activation="relu",
                alpha=1e-4,
                learning_rate_init=1e-3,
                max_iter=self.max_iter,
                random_state=self.seed,
                early_stopping=True,
                n_iter_no_change=25,
            ),
        )
        self.model_.fit(x, y)
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        history = context.copy()
        preds = []
        for _ in range(horizon):
            if len(history) < self.lag:
                pad = np.repeat(history[:1], self.lag - len(history), axis=0)
                window = np.vstack([pad, history])
            else:
                window = history[-self.lag :]
            pred = np.asarray(self.model_.predict(window.reshape(1, -1))[0])
            preds.append(pred)
            history = np.vstack([history, pred])
        return np.asarray(preds)


class OracleSCMForecaster:
    name = "oracle_scm"

    def __init__(self, observed_future: np.ndarray, do_future: np.ndarray):
        self.observed_future = observed_future
        self.do_future = do_future

    def fit(self, series: np.ndarray) -> "OracleSCMForecaster":
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        if getattr(self, "_next_is_do", False):
            return self.do_future[:horizon]
        return self.observed_future[:horizon]

    def forecast_observed(self, horizon: int) -> np.ndarray:
        return self.observed_future[:horizon]

    def forecast_do(self, horizon: int) -> np.ndarray:
        return self.do_future[:horizon]


def build_forecasters(seed: int, include_mlp: bool = True) -> List[Forecaster]:
    models: List[Forecaster] = [
        PersistenceForecaster(),
        RidgeVARForecaster(lag=4, name="ridge_var_lag4"),
        RidgeVARForecaster(lag=12, name="ridge_var_lag12"),
    ]
    if include_mlp:
        models.append(MLPForecaster(seed=seed, name="mlp_lag12"))
    return models


def model_metadata(model: Forecaster) -> Dict[str, object]:
    return {
        "name": getattr(model, "name", model.__class__.__name__),
        "class": model.__class__.__name__,
    }
