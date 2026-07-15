from __future__ import annotations

import numpy as np


def _symmetric_matrix(value: np.ndarray, *, name: str) -> np.ndarray:
    matrix = np.asarray(value, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError(f"{name} must be a square matrix")
    if not np.all(np.isfinite(matrix)):
        raise ValueError(f"{name} must be finite")
    if not np.allclose(matrix, matrix.T, atol=1e-10, rtol=1e-10):
        raise ValueError(f"{name} must be symmetric")
    return 0.5 * (matrix + matrix.T)


def _vector(value: np.ndarray, *, name: str, dimension: int | None = None) -> np.ndarray:
    vector = np.asarray(value, dtype=np.float64)
    if vector.ndim != 1:
        raise ValueError(f"{name} must be a vector")
    if dimension is not None and vector.shape != (dimension,):
        raise ValueError(f"{name} has the wrong dimension")
    if not np.all(np.isfinite(vector)):
        raise ValueError(f"{name} must be finite")
    return vector


def _nonnegative_spectrum(value: np.ndarray, *, name: str) -> np.ndarray:
    spectrum = _vector(value, name=name)
    if np.any(spectrum < 0.0):
        raise ValueError(f"{name} must be nonnegative")
    return spectrum


def ridge_deployment_risk(
    information: np.ndarray,
    deployment_covariance: np.ndarray,
    target: np.ndarray,
    ridge: float,
    *,
    tolerance: float = 1e-10,
) -> float:
    """Exact noiseless deployment risk for a minimum-norm no-intercept ridge fit."""

    design = _symmetric_matrix(information, name="information")
    covariance = _symmetric_matrix(
        deployment_covariance, name="deployment_covariance"
    )
    if covariance.shape != design.shape:
        raise ValueError("information and deployment_covariance must align")
    theta = _vector(target, name="target", dimension=design.shape[0])
    ridge = float(ridge)
    if not np.isfinite(ridge) or ridge < 0.0:
        raise ValueError("ridge must be finite and nonnegative")
    if float(np.min(np.linalg.eigvalsh(design))) < -tolerance:
        raise ValueError("information must be positive semidefinite")
    if float(np.min(np.linalg.eigvalsh(covariance))) < -tolerance:
        raise ValueError("deployment_covariance must be positive semidefinite")

    if ridge > 0.0:
        error = ridge * np.linalg.solve(
            design + ridge * np.eye(design.shape[0]), theta
        )
    else:
        identified = np.linalg.pinv(design, rcond=tolerance) @ design
        error = (np.eye(design.shape[0]) - identified) @ theta
    return float(error @ covariance @ error)


def diagonal_ridge_deployment_risk(
    information_spectrum: np.ndarray,
    deployment_spectrum: np.ndarray,
    target_coordinates: np.ndarray,
    ridge: float,
    *,
    tolerance: float = 1e-10,
) -> float:
    """Risk when information and deployment covariance share an eigenbasis."""

    information = _nonnegative_spectrum(
        information_spectrum, name="information_spectrum"
    )
    deployment = _nonnegative_spectrum(
        deployment_spectrum, name="deployment_spectrum"
    )
    target = _vector(
        target_coordinates,
        name="target_coordinates",
        dimension=information.shape[0],
    )
    if deployment.shape != information.shape:
        raise ValueError("information_spectrum and deployment_spectrum must align")
    ridge = float(ridge)
    if not np.isfinite(ridge) or ridge < 0.0:
        raise ValueError("ridge must be finite and nonnegative")

    relevant_energy = deployment * target**2
    if ridge > 0.0:
        shrinkage = ridge / (information + ridge)
    else:
        shrinkage = (information <= tolerance).astype(np.float64)
    return float(np.sum(relevant_energy * shrinkage**2))


def coordinatewise_information_dominates(
    candidate_spectrum: np.ndarray,
    baseline_spectrum: np.ndarray,
    deployment_spectrum: np.ndarray,
    target_coordinates: np.ndarray,
    *,
    tolerance: float = 1e-10,
) -> bool:
    """Whether a candidate has no less information in every relevant direction."""

    candidate = _nonnegative_spectrum(candidate_spectrum, name="candidate_spectrum")
    baseline = _nonnegative_spectrum(baseline_spectrum, name="baseline_spectrum")
    deployment = _nonnegative_spectrum(
        deployment_spectrum, name="deployment_spectrum"
    )
    target = _vector(
        target_coordinates,
        name="target_coordinates",
        dimension=candidate.shape[0],
    )
    if baseline.shape != candidate.shape or deployment.shape != candidate.shape:
        raise ValueError("all spectra must align")
    relevant = deployment * target**2 > tolerance
    return bool(np.all(candidate[relevant] + tolerance >= baseline[relevant]))


def recovered_direction_gap(
    deployment_mass: float,
    target_coordinate: float,
    recovered_information: float,
    ridge: float,
) -> float:
    """Risk removed by adding information to one previously unobserved direction."""

    deployment_mass = float(deployment_mass)
    target_coordinate = float(target_coordinate)
    recovered_information = float(recovered_information)
    ridge = float(ridge)
    values = (deployment_mass, target_coordinate, recovered_information, ridge)
    if not all(np.isfinite(value) for value in values):
        raise ValueError("gap inputs must be finite")
    if deployment_mass < 0.0 or recovered_information < 0.0 or ridge < 0.0:
        raise ValueError("deployment mass, information, and ridge must be nonnegative")
    if recovered_information == 0.0:
        return 0.0
    residual_fraction = 0.0 if ridge == 0.0 else ridge / (
        recovered_information + ridge
    )
    return float(
        deployment_mass * target_coordinate**2 * (1.0 - residual_fraction**2)
    )

