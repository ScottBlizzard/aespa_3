from __future__ import annotations

import numpy as np


READOUTS = (
    "ridge",
    "gated_ridge",
    "radius_1nn",
    "standardized_5nn",
    "extra_trees",
    "gated_extra_trees",
)


class RidgeProbe:
    def __init__(self, ridge: float = 10.0):
        if ridge < 0:
            raise ValueError("ridge must be nonnegative")
        self.ridge = float(ridge)

    def fit(self, x: np.ndarray, y: np.ndarray) -> "RidgeProbe":
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        if x.ndim != 2 or len(x) != len(y) or not len(x):
            raise ValueError("x and y must have the same nonzero sample count")
        self.mean_ = x.mean(axis=0, keepdims=True)
        self.scale_ = x.std(axis=0, keepdims=True) + 1e-8
        standardized = (x - self.mean_) / self.scale_
        design = np.column_stack([standardized, np.ones(len(standardized))])
        penalty = self.ridge * np.eye(design.shape[1])
        penalty[-1, -1] = 0.0
        self.coef_ = np.linalg.solve(
            design.T @ design + penalty,
            design.T @ y,
        )
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        values = (np.asarray(x, dtype=np.float64) - self.mean_) / self.scale_
        design = np.column_stack([values, np.ones(len(values))])
        return np.asarray(design @ self.coef_, dtype=np.float64)


class StandardizedKNNProbe:
    def __init__(self, neighbors: int = 5, standardize: bool = True):
        if neighbors < 1:
            raise ValueError("neighbors must be positive")
        self.neighbors = int(neighbors)
        self.standardize = bool(standardize)

    def fit(self, x: np.ndarray, y: np.ndarray) -> "StandardizedKNNProbe":
        try:
            from sklearn.neighbors import KNeighborsRegressor
        except Exception as exc:  # pragma: no cover - dependency guard
            raise RuntimeError("StandardizedKNNProbe requires scikit-learn") from exc

        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        if len(x) != len(y) or not len(x):
            raise ValueError("x and y must have the same nonzero length")
        self.mean_ = x.mean(axis=0, keepdims=True)
        self.scale_ = x.std(axis=0, keepdims=True) + 1e-8
        transformed = self._transform(x)
        self.regressor_ = KNeighborsRegressor(
            n_neighbors=min(self.neighbors, len(x)),
            weights="distance",
            metric="euclidean",
        ).fit(transformed, y)
        return self

    def _transform(self, x: np.ndarray) -> np.ndarray:
        values = np.asarray(x, dtype=np.float64)
        if not self.standardize:
            return values
        return (values - self.mean_) / self.scale_

    def predict(self, x: np.ndarray) -> np.ndarray:
        return np.asarray(self.regressor_.predict(self._transform(x)), dtype=np.float32)


class ExtraTreesProbe:
    def __init__(
        self,
        estimators: int = 128,
        min_samples_leaf: int = 2,
        random_state: int = 0,
    ):
        self.estimators = int(estimators)
        self.min_samples_leaf = int(min_samples_leaf)
        self.random_state = int(random_state)

    def fit(self, x: np.ndarray, y: np.ndarray) -> "ExtraTreesProbe":
        try:
            from sklearn.ensemble import ExtraTreesRegressor
        except Exception as exc:  # pragma: no cover - dependency guard
            raise RuntimeError("ExtraTreesProbe requires scikit-learn") from exc

        self.regressor_ = ExtraTreesRegressor(
            n_estimators=self.estimators,
            min_samples_leaf=self.min_samples_leaf,
            max_features=1.0,
            random_state=self.random_state,
            n_jobs=1,
        ).fit(np.asarray(x, dtype=np.float32), np.asarray(y, dtype=np.float32))
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        return np.asarray(self.regressor_.predict(x), dtype=np.float32)


class GatedExtraTreesProbe(ExtraTreesProbe):
    def __init__(
        self,
        estimators: int = 128,
        min_samples_leaf: int = 2,
        random_state: int = 0,
        effect_threshold: float = 0.20,
    ):
        super().__init__(estimators, min_samples_leaf, random_state)
        self.effect_threshold = float(effect_threshold)

    def fit(self, x: np.ndarray, y: np.ndarray) -> "GatedExtraTreesProbe":
        try:
            from sklearn.ensemble import ExtraTreesClassifier
        except Exception as exc:  # pragma: no cover - dependency guard
            raise RuntimeError("GatedExtraTreesProbe requires scikit-learn") from exc

        super().fit(x, y)
        effect_labels = (
            np.abs(np.asarray(y, dtype=np.float64).mean(axis=1)) >= self.effect_threshold
        ).astype(int)
        unique = np.unique(effect_labels)
        if len(unique) == 1:
            self.constant_prob_ = float(unique[0])
            self.classifier_ = None
            return self
        self.constant_prob_ = None
        self.classifier_ = ExtraTreesClassifier(
            n_estimators=self.estimators,
            min_samples_leaf=self.min_samples_leaf,
            max_features="sqrt",
            class_weight="balanced",
            random_state=self.random_state + 1,
            n_jobs=1,
        ).fit(np.asarray(x, dtype=np.float32), effect_labels)
        return self

    def predict_gate_proba(self, x: np.ndarray) -> np.ndarray:
        if self.classifier_ is None:
            return np.full(len(x), self.constant_prob_, dtype=np.float32)
        return np.asarray(self.classifier_.predict_proba(x)[:, 1], dtype=np.float32)

    def predict(self, x: np.ndarray) -> np.ndarray:
        delta = super().predict(x)
        return delta * self.predict_gate_proba(x)[:, None]
