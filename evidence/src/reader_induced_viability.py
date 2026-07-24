from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class EndogenousViabilitySeparation:
    neutral_endpoint_risks: tuple[float, float]
    neutral_midpoint_risk: float
    coupled_endpoint_risks: tuple[float, float]
    coupled_midpoint_risk: float
    diagnostic_information_identical: bool
    action_only_constraint_can_represent_both: bool


@dataclass(frozen=True)
class NonconvexRidgeViability:
    risk_threshold: float
    first_endpoint_risk: float
    second_endpoint_risk: float
    midpoint_risk: float
    first_endpoint_viable: bool
    second_endpoint_viable: bool
    midpoint_viable: bool
    convex_constraint_representation_possible: bool


@dataclass(frozen=True)
class AdaptiveReaderCertificate:
    dimension: int
    budget: int
    failure_probability: float
    net_radius: float
    log_net_cardinality_upper: float
    uniform_gradient_deviation_bound: float
    parameter_deviation_bound: float
    deployment_risk_deviation_bound: float


def ridge_population_parameter(
    action_weights: Sequence[float],
    gram_matrices: np.ndarray,
    cross_moments: np.ndarray,
    ridge_lambda: float,
) -> np.ndarray:
    """Population parameter of a finite-action no-intercept ridge reader."""

    weights, grams, crosses = _validate_system(
        action_weights,
        gram_matrices,
        cross_moments,
        ridge_lambda,
    )
    dimension = crosses.shape[1]
    hessian = np.tensordot(weights, grams, axes=(0, 0))
    hessian = hessian + ridge_lambda * np.eye(dimension)
    right_hand_side = weights @ crosses
    return np.linalg.solve(hessian, right_hand_side)


def quadratic_deployment_excess_risk(
    parameter: np.ndarray,
    target_parameter: np.ndarray,
    deployment_covariance: np.ndarray,
) -> float:
    """Evaluate (w-w*)^T Gamma (w-w*) with shape and PSD checks."""

    parameter = np.asarray(parameter, dtype=np.float64)
    target = np.asarray(target_parameter, dtype=np.float64)
    covariance = np.asarray(deployment_covariance, dtype=np.float64)
    if parameter.ndim != 1 or target.shape != parameter.shape:
        raise ValueError("parameter and target_parameter must be equal-size vectors")
    if covariance.shape != (parameter.size, parameter.size):
        raise ValueError("deployment_covariance has incompatible shape")
    if not np.allclose(covariance, covariance.T, atol=1e-12):
        raise ValueError("deployment_covariance must be symmetric")
    if np.linalg.eigvalsh(covariance).min() < -1e-10:
        raise ValueError("deployment_covariance must be positive semidefinite")
    difference = parameter - target
    return float(difference @ covariance @ difference)


def ridge_reader_risk(
    action_weights: Sequence[float],
    gram_matrices: np.ndarray,
    cross_moments: np.ndarray,
    ridge_lambda: float,
    target_parameter: np.ndarray,
    deployment_covariance: np.ndarray,
) -> float:
    parameter = ridge_population_parameter(
        action_weights,
        gram_matrices,
        cross_moments,
        ridge_lambda,
    )
    return quadratic_deployment_excess_risk(
        parameter,
        target_parameter,
        deployment_covariance,
    )


def ridge_weight_directional_derivative(
    action_weights: Sequence[float],
    weight_direction: Sequence[float],
    gram_matrices: np.ndarray,
    cross_moments: np.ndarray,
    ridge_lambda: float,
) -> np.ndarray:
    """Implicit derivative of the reader along a simplex-tangent direction."""

    weights, grams, crosses = _validate_system(
        action_weights,
        gram_matrices,
        cross_moments,
        ridge_lambda,
    )
    direction = np.asarray(weight_direction, dtype=np.float64)
    if direction.shape != weights.shape:
        raise ValueError("weight_direction has incompatible shape")
    if not np.isclose(direction.sum(), 0.0, atol=1e-12):
        raise ValueError("weight_direction must sum to zero")

    parameter = ridge_population_parameter(
        weights,
        grams,
        crosses,
        ridge_lambda,
    )
    dimension = crosses.shape[1]
    hessian = np.tensordot(weights, grams, axes=(0, 0))
    hessian = hessian + ridge_lambda * np.eye(dimension)
    gradient_direction = np.zeros(dimension, dtype=np.float64)
    for coefficient, gram, cross in zip(
        direction, grams, crosses, strict=True
    ):
        gradient_direction += coefficient * (gram @ parameter - cross)
    return -np.linalg.solve(hessian, gradient_direction)


def parameter_deviation_from_gradient(
    empirical_gradient_norm: float,
    strong_convexity: float,
) -> float:
    """Strong-convexity bound ||w_hat-w(q)|| <= ||grad F_hat(w(q))||/mu."""

    if empirical_gradient_norm < 0.0:
        raise ValueError("empirical_gradient_norm must be nonnegative")
    if strong_convexity <= 0.0:
        raise ValueError("strong_convexity must be positive")
    return empirical_gradient_norm / strong_convexity


def adaptive_reader_certificate(
    dimension: int,
    budget: int,
    parameter_radius: float,
    gradient_coordinate_bound: float,
    gradient_lipschitz: float,
    strong_convexity: float,
    deployment_risk_lipschitz: float,
    failure_probability: float,
    *,
    net_radius: float | None = None,
) -> AdaptiveReaderCertificate:
    """Uniform finite-sample certificate for predictable adaptive actions.

    Assume reader parameters lie in a Euclidean ball of radius ``R``. Every
    coordinate of a per-response gradient is bounded by ``G``, and the vector
    gradient is ``L``-Lipschitz in the parameter. A covering-net union bound and
    coordinatewise Azuma control the empirical gradient uniformly, including at
    the random population minimizer induced by the final adaptive action counts.
    """

    if dimension < 1:
        raise ValueError("dimension must be positive")
    if budget < 1:
        raise ValueError("budget must be positive")
    if parameter_radius <= 0.0:
        raise ValueError("parameter_radius must be positive")
    if gradient_coordinate_bound <= 0.0:
        raise ValueError("gradient_coordinate_bound must be positive")
    if gradient_lipschitz < 0.0:
        raise ValueError("gradient_lipschitz must be nonnegative")
    if strong_convexity <= 0.0:
        raise ValueError("strong_convexity must be positive")
    if deployment_risk_lipschitz < 0.0:
        raise ValueError("deployment_risk_lipschitz must be nonnegative")
    if not 0.0 < failure_probability < 1.0:
        raise ValueError("failure_probability must lie in (0, 1)")
    if net_radius is None:
        net_radius = parameter_radius / np.sqrt(float(budget))
    if not 0.0 < net_radius <= parameter_radius:
        raise ValueError("net_radius must lie in (0, parameter_radius]")

    log_net_cardinality = dimension * np.log1p(
        2.0 * parameter_radius / net_radius
    )
    log_union_size = (
        np.log(2.0 * dimension / failure_probability)
        + log_net_cardinality
    )
    coordinate_deviation = gradient_coordinate_bound * np.sqrt(
        8.0 * log_union_size / budget
    )
    uniform_gradient_deviation = (
        np.sqrt(float(dimension)) * coordinate_deviation
        + 2.0 * gradient_lipschitz * net_radius
    )
    parameter_deviation = uniform_gradient_deviation / strong_convexity
    return AdaptiveReaderCertificate(
        dimension=dimension,
        budget=budget,
        failure_probability=failure_probability,
        net_radius=float(net_radius),
        log_net_cardinality_upper=float(log_net_cardinality),
        uniform_gradient_deviation_bound=float(uniform_gradient_deviation),
        parameter_deviation_bound=float(parameter_deviation),
        deployment_risk_deviation_bound=float(
            deployment_risk_lipschitz * parameter_deviation
        ),
    )


def endogenous_viability_separation(
    ridge_lambda: float = 1.0,
) -> EndogenousViabilitySeparation:
    """Same actions and diagnostic KL, different correction laws and Q_rho.

    The neutral system has zero action-response cross moments. The coupled
    system is the population form of the paired model Y=U^2 with U in {-1,+1}.
    Both can use exactly the same diagnostic channel, so action identities and
    information numbers alone cannot determine terminal reader viability.
    """

    if ridge_lambda <= 0.0:
        raise ValueError("ridge_lambda must be positive")
    grams = np.ones((2, 1, 1), dtype=np.float64)
    neutral_crosses = np.zeros((2, 1), dtype=np.float64)
    coupled_crosses = np.array([[1.0], [-1.0]], dtype=np.float64)
    target = np.zeros(1, dtype=np.float64)
    deployment_covariance = np.ones((1, 1), dtype=np.float64)
    endpoint_weights = ([1.0, 0.0], [0.0, 1.0])
    midpoint = [0.5, 0.5]

    neutral_endpoint_risks = tuple(
        ridge_reader_risk(
            weights,
            grams,
            neutral_crosses,
            ridge_lambda,
            target,
            deployment_covariance,
        )
        for weights in endpoint_weights
    )
    coupled_endpoint_risks = tuple(
        ridge_reader_risk(
            weights,
            grams,
            coupled_crosses,
            ridge_lambda,
            target,
            deployment_covariance,
        )
        for weights in endpoint_weights
    )
    neutral_midpoint_risk = ridge_reader_risk(
        midpoint,
        grams,
        neutral_crosses,
        ridge_lambda,
        target,
        deployment_covariance,
    )
    coupled_midpoint_risk = ridge_reader_risk(
        midpoint,
        grams,
        coupled_crosses,
        ridge_lambda,
        target,
        deployment_covariance,
    )
    return EndogenousViabilitySeparation(
        neutral_endpoint_risks=neutral_endpoint_risks,
        neutral_midpoint_risk=neutral_midpoint_risk,
        coupled_endpoint_risks=coupled_endpoint_risks,
        coupled_midpoint_risk=coupled_midpoint_risk,
        diagnostic_information_identical=True,
        action_only_constraint_can_represent_both=False,
    )


def nonconvex_ridge_viability_witness() -> NonconvexRidgeViability:
    """Bounded two-action ridge system with a nonconvex viable allocation set.

    Each action has one deterministic bounded feature-target response. Both
    pure allocations have low deployment excess risk, but their 50/50 mixture
    has high risk because the two action-specific geometries rotate the fitted
    parameter in incompatible directions.
    """

    grams, crosses, target_parameter, deployment_covariance, ridge_lambda = (
        _nonconvex_ridge_system()
    )
    risk_threshold = 0.1

    first_risk = ridge_reader_risk(
        [1.0, 0.0],
        grams,
        crosses,
        ridge_lambda,
        target_parameter,
        deployment_covariance,
    )
    second_risk = ridge_reader_risk(
        [0.0, 1.0],
        grams,
        crosses,
        ridge_lambda,
        target_parameter,
        deployment_covariance,
    )
    midpoint_risk = ridge_reader_risk(
        [0.5, 0.5],
        grams,
        crosses,
        ridge_lambda,
        target_parameter,
        deployment_covariance,
    )
    return NonconvexRidgeViability(
        risk_threshold=risk_threshold,
        first_endpoint_risk=first_risk,
        second_endpoint_risk=second_risk,
        midpoint_risk=midpoint_risk,
        first_endpoint_viable=first_risk <= risk_threshold,
        second_endpoint_viable=second_risk <= risk_threshold,
        midpoint_viable=midpoint_risk <= risk_threshold,
        convex_constraint_representation_possible=False,
    )


def nonconvex_ridge_mixture_risk(first_action_fraction: float) -> float:
    """Exact risk curve used by the bounded nonconvex ridge witness."""

    if not 0.0 <= first_action_fraction <= 1.0:
        raise ValueError("first_action_fraction must lie in [0, 1]")
    grams, crosses, target, covariance, ridge_lambda = _nonconvex_ridge_system()
    return ridge_reader_risk(
        [first_action_fraction, 1.0 - first_action_fraction],
        grams,
        crosses,
        ridge_lambda,
        target,
        covariance,
    )


def _nonconvex_ridge_system(
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
    root_two = np.sqrt(2.0)
    features = np.array(
        [
            [2.0 * root_two, 2.0 * root_two],
            [2.0 * root_two, root_two],
        ],
        dtype=np.float64,
    )
    targets = np.array(
        [-1.0 / root_two, 1.0 / root_two],
        dtype=np.float64,
    )
    grams = np.array([np.outer(feature, feature) for feature in features])
    crosses = features * targets[:, None]
    return (
        grams,
        crosses,
        np.zeros(2, dtype=np.float64),
        np.eye(2, dtype=np.float64),
        0.1,
    )


def _validate_system(
    action_weights: Sequence[float],
    gram_matrices: np.ndarray,
    cross_moments: np.ndarray,
    ridge_lambda: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    weights = np.asarray(action_weights, dtype=np.float64)
    grams = np.asarray(gram_matrices, dtype=np.float64)
    crosses = np.asarray(cross_moments, dtype=np.float64)
    if weights.ndim != 1 or weights.size < 1:
        raise ValueError("action_weights must be a nonempty vector")
    if np.any(weights < 0.0) or not np.isclose(weights.sum(), 1.0, atol=1e-12):
        raise ValueError("action_weights must lie on the probability simplex")
    if grams.ndim != 3 or grams.shape[0] != weights.size:
        raise ValueError("gram_matrices must have shape (actions, d, d)")
    if grams.shape[1] != grams.shape[2]:
        raise ValueError("each Gram matrix must be square")
    if crosses.shape != (weights.size, grams.shape[1]):
        raise ValueError("cross_moments must have shape (actions, d)")
    if ridge_lambda <= 0.0:
        raise ValueError("ridge_lambda must be positive")
    if not np.allclose(grams, grams.transpose(0, 2, 1), atol=1e-12):
        raise ValueError("Gram matrices must be symmetric")
    if min(np.linalg.eigvalsh(gram).min() for gram in grams) < -1e-10:
        raise ValueError("Gram matrices must be positive semidefinite")
    return weights, grams, crosses
