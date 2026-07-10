from __future__ import annotations

from typing import Dict

import numpy as np

from fi_bench import TrapInstance


def rmse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


def effect(series_do: np.ndarray, series_obs: np.ndarray, outcome: int) -> float:
    return float(np.mean(series_do[:, outcome] - series_obs[:, outcome]))


def false_intervention_claim(
    true_effect: float,
    pred_effect: float,
    threshold: float = 0.20,
) -> bool:
    true_large = abs(true_effect) >= threshold
    pred_large = abs(pred_effect) >= threshold
    if pred_large and not true_large:
        return True
    if pred_large and true_large and np.sign(pred_effect) != np.sign(true_effect):
        return True
    if true_large and abs(pred_effect - true_effect) > max(threshold, abs(true_effect) * 0.75):
        return True
    return False


def evaluate_predictions(
    instance: TrapInstance,
    forecast_obs: np.ndarray,
    forecast_do: np.ndarray,
) -> Dict[str, float]:
    outcome = instance.intervention.outcome
    target = instance.intervention.target
    obs_future = instance.observed_future
    do_future = instance.do_future

    true_eff = effect(do_future, obs_future, outcome)
    pred_eff = effect(forecast_do, forecast_obs, outcome)
    target_true_eff = effect(do_future, obs_future, target)
    target_pred_eff = effect(forecast_do, forecast_obs, target)

    forecast_error = rmse(forecast_obs[:, outcome], obs_future[:, outcome])
    intervention_error = rmse(forecast_do[:, outcome], do_future[:, outcome])
    effect_error = abs(pred_eff - true_eff)
    false_claim = false_intervention_claim(true_eff, pred_eff)
    gap_ratio = intervention_error / (forecast_error + 1e-8)

    return {
        "forecast_error": forecast_error,
        "intervention_error": intervention_error,
        "effect_error": float(effect_error),
        "true_effect": float(true_eff),
        "pred_effect": float(pred_eff),
        "target_true_effect": float(target_true_eff),
        "target_pred_effect": float(target_pred_eff),
        "false_intervention_claim": float(false_claim),
        "forecast_intervention_gap_raw": float(intervention_error - forecast_error),
        "gap_ratio": float(gap_ratio),
    }
