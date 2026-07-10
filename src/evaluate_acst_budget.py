from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence

import numpy as np

from evaluate_representation_probe import (
    RidgeProbe,
    build_observational_training_set,
    direct_rollout_feature,
    parse_seeds,
    resolve_device,
    train_tcn,
)
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from metrics import evaluate_predictions


NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


@dataclass
class CachedExample:
    instance: TrapInstance
    feature: np.ndarray
    true_delta: np.ndarray
    forecast_obs: np.ndarray
    forecast_do_direct: np.ndarray
    direct_metrics: Dict[str, float]
    scores: Dict[str, float]


class GatedRidgeProbe:
    def __init__(
        self,
        ridge: float = 10.0,
        effect_threshold: float = 0.20,
        gate_threshold: float = 0.50,
        gate_mode: str = "soft",
    ):
        self.ridge = ridge
        self.effect_threshold = effect_threshold
        self.gate_threshold = gate_threshold
        self.gate_mode = gate_mode

    def fit(self, x: np.ndarray, y: np.ndarray) -> "GatedRidgeProbe":
        self.regressor_ = RidgeProbe(ridge=self.ridge).fit(x, y)
        effect_labels = (np.abs(y.mean(axis=1)) >= self.effect_threshold).astype(int)
        unique = np.unique(effect_labels)
        if len(unique) == 1:
            self.constant_prob_ = float(unique[0])
            self.classifier_ = None
            return self

        try:
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
        except Exception as exc:  # pragma: no cover - dependency guard
            raise RuntimeError("GatedRidgeProbe requires scikit-learn") from exc

        self.constant_prob_ = None
        self.classifier_ = make_pipeline(
            StandardScaler(),
            LogisticRegression(
                C=1.0,
                class_weight="balanced",
                max_iter=1000,
                random_state=0,
            ),
        )
        self.classifier_.fit(x, effect_labels)
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        delta = self.regressor_.predict(x)
        prob = self.predict_gate_proba(x)
        if self.gate_mode == "hard":
            scale = (prob >= self.gate_threshold).astype(np.float32)
        else:
            scale = prob.astype(np.float32)
        return delta * scale[:, None]

    def predict_gate_proba(self, x: np.ndarray) -> np.ndarray:
        if self.classifier_ is None:
            prob = np.full((len(x),), self.constant_prob_, dtype=np.float32)
        else:
            prob = self.classifier_.predict_proba(x)[:, 1]
        return np.asarray(prob, dtype=np.float32)


def parse_budgets(spec: str) -> List[int]:
    return [int(x) for x in spec.split(",") if x.strip()]


def write_csv(rows: Sequence[Dict[str, object]], path: Path, fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def cache_examples(
    tcn,
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    include_trap_features: bool,
) -> List[CachedExample]:
    cached = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, train_length, horizon, noise_scale)
            feature, forecast_obs, forecast_do = direct_rollout_feature(
                tcn, instance, horizon, traps, include_trap_features
            )
            outcome = instance.intervention.outcome
            true_delta = instance.do_future[:, outcome] - instance.observed_future[:, outcome]
            direct_metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
            predicted_effect = abs(float(direct_metrics["pred_effect"]))
            forecast_error = float(direct_metrics["forecast_error"])
            repr_shift = float(np.linalg.norm(feature))
            scores = {
                "random": 0.0,
                "forecast_error": forecast_error,
                "effect_claim": predicted_effect,
                "acst": predicted_effect / (forecast_error + 0.05),
                "acst_shift": predicted_effect / (forecast_error + 0.05) + 0.01 * repr_shift,
                "repr_shift": repr_shift,
            }
            cached.append(
                CachedExample(
                    instance=instance,
                    feature=feature,
                    true_delta=true_delta.astype(np.float32),
                    forecast_obs=forecast_obs,
                    forecast_do_direct=forecast_do,
                    direct_metrics=direct_metrics,
                    scores=scores,
                )
            )
    return cached


def row_from_metrics(
    example: CachedExample,
    metrics: Dict[str, float],
    strategy: str,
    budget: int,
    repeat: int,
    model: str,
) -> Dict[str, object]:
    instance = example.instance
    return {
        "strategy": strategy,
        "budget": budget,
        "repeat": repeat,
        "model": model,
        "trap": instance.trap,
        "seed": instance.seed,
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_probe_on_cache(
    probe: RidgeProbe,
    test_cache: Sequence[CachedExample],
    strategy: str,
    budget: int,
    repeat: int,
    model: str,
) -> List[Dict[str, object]]:
    rows = []
    for example in test_cache:
        pred_delta = probe.predict(example.feature[None, :])[0]
        forecast_do = example.forecast_obs.copy()
        outcome = example.instance.intervention.outcome
        forecast_do[:, outcome] = example.forecast_obs[:, outcome] + pred_delta
        metrics = evaluate_predictions(example.instance, example.forecast_obs, forecast_do)
        rows.append(row_from_metrics(example, metrics, strategy, budget, repeat, model))
    return rows


def exposure_rows(
    pool: Sequence[CachedExample],
    selected: Sequence[int],
    strategy: str,
    budget: int,
    repeat: int,
) -> List[Dict[str, object]]:
    rows = []
    for idx in selected:
        example = pool[int(idx)]
        rows.append(
            row_from_metrics(
                example,
                example.direct_metrics,
                strategy,
                budget,
                repeat,
                "tcn_direct_selected_probe",
            )
        )
    return rows


def direct_rows(test_cache: Sequence[CachedExample], strategy: str, repeat: int) -> List[Dict[str, object]]:
    return [
        row_from_metrics(example, example.direct_metrics, strategy, 0, repeat, "tcn_direct")
        for example in test_cache
    ]


def strategy_scores(pool: Sequence[CachedExample], strategy: str) -> np.ndarray:
    """Return high-is-better acquisition scores for a strategy.

    The BICD scores are surrogates for budgeted intervention-claim discovery:
    select probes that are likely to expose unsupported do-claims under good
    observational forecast evidence. The oracle score is for headroom analysis
    only and must not be described as a usable acquisition rule.
    """
    effect = np.asarray([example.scores["effect_claim"] for example in pool], dtype=np.float32)
    forecast_error = np.asarray([example.scores["forecast_error"] for example in pool], dtype=np.float32)
    forecast_conf = normalize(forecast_error, reverse=True)
    effect_norm = normalize(effect)
    repr_shift = normalize(np.asarray([example.scores["repr_shift"] for example in pool], dtype=np.float32))

    if strategy == "acst_product":
        return effect_norm * (0.25 + 0.75 * forecast_conf)
    if strategy == "claim_margin":
        return effect_norm + forecast_conf - 1.0
    if strategy == "bicd":
        return 0.55 * effect_norm + 0.35 * forecast_conf + 0.10 * repr_shift
    if strategy == "oracle_false":
        false = np.asarray(
            [float(example.direct_metrics["false_intervention_claim"]) for example in pool],
            dtype=np.float32,
        )
        effect_error = normalize(
            np.asarray([float(example.direct_metrics["effect_error"]) for example in pool], dtype=np.float32)
        )
        return 0.90 * false + 0.10 * effect_error
    if strategy in pool[0].scores:
        return np.asarray([example.scores[strategy] for example in pool], dtype=np.float32)
    raise ValueError(f"Unknown acquisition strategy {strategy!r}")


def select_indices(
    pool: Sequence[CachedExample],
    strategy: str,
    budget: int,
    rng: np.random.Generator,
) -> np.ndarray:
    budget = min(budget, len(pool))
    if strategy == "random":
        return rng.permutation(len(pool))[:budget]
    if strategy == "acst_mixed":
        warmup = min(budget, max(5, budget // 4))
        random_part = rng.permutation(len(pool))[:warmup]
        scores = np.asarray([example.scores["acst"] for example in pool])
        scores[random_part] = -np.inf
        active_part = np.argsort(-scores)[: budget - warmup]
        return np.concatenate([random_part, active_part])
    if strategy == "acst_contrast":
        return select_contrast_indices(pool, budget)
    if strategy == "acst_diverse":
        return select_diverse_indices(pool, budget, score_name="acst", risk_weight=0.55)
    if strategy == "acst_frontier":
        return select_frontier_indices(pool, budget)
    if strategy == "bicd_diverse":
        return select_diverse_indices(pool, budget, score_name="bicd", risk_weight=0.65)
    if strategy == "bicd_adaptive":
        return select_adaptive_bicd_indices(pool, budget, rng)
    scores = strategy_scores(pool, strategy)
    return np.argsort(-scores)[:budget]


def normalize(values: np.ndarray, reverse: bool = False) -> np.ndarray:
    arr = np.asarray(values, dtype=np.float32)
    if reverse:
        arr = -arr
    return (arr - arr.min()) / (arr.max() - arr.min() + 1e-6)


def select_frontier_indices(pool: Sequence[CachedExample], budget: int) -> np.ndarray:
    """Select high-risk probes from the effect/forecast/diversity frontier.

    The first term targets confident intervention claims, the second term
    rewards good observational forecasting evidence, and the greedy diversity
    term avoids spending the whole budget on near-duplicate high-risk probes.
    """
    if budget <= 0:
        return np.asarray([], dtype=int)
    budget = min(budget, len(pool))
    features = np.asarray([example.feature for example in pool], dtype=np.float32)
    features = (features - features.mean(axis=0, keepdims=True)) / (features.std(axis=0, keepdims=True) + 1e-6)
    effect = normalize(np.asarray([example.scores["effect_claim"] for example in pool]))
    forecast_conf = normalize(np.asarray([example.scores["forecast_error"] for example in pool]), reverse=True)
    repr_shift = normalize(np.asarray([example.scores["repr_shift"] for example in pool]))
    base_risk = 0.50 * effect + 0.35 * forecast_conf + 0.15 * repr_shift

    selected = [int(np.argmax(base_risk))]
    remaining = np.ones(len(pool), dtype=bool)
    remaining[selected[0]] = False
    min_dist = np.linalg.norm(features - features[selected[0]], axis=1)

    while len(selected) < budget:
        diversity = min_dist / (min_dist.max() + 1e-6)
        score = 0.75 * base_risk + 0.25 * diversity
        score[~remaining] = -np.inf
        next_idx = int(np.argmax(score))
        selected.append(next_idx)
        remaining[next_idx] = False
        min_dist = np.minimum(min_dist, np.linalg.norm(features - features[next_idx], axis=1))
    return np.asarray(selected, dtype=int)


def select_diverse_indices(
    pool: Sequence[CachedExample],
    budget: int,
    score_name: str,
    risk_weight: float,
) -> np.ndarray:
    if budget <= 0:
        return np.asarray([], dtype=int)
    features = np.asarray([example.feature for example in pool], dtype=np.float32)
    features = (features - features.mean(axis=0, keepdims=True)) / (features.std(axis=0, keepdims=True) + 1e-6)
    risk = strategy_scores(pool, score_name)
    risk = (risk - risk.min()) / (risk.max() - risk.min() + 1e-6)

    selected = [int(np.argmax(risk))]
    remaining = np.ones(len(pool), dtype=bool)
    remaining[selected[0]] = False
    min_dist = np.linalg.norm(features - features[selected[0]], axis=1)

    while len(selected) < min(budget, len(pool)):
        diversity = min_dist / (min_dist.max() + 1e-6)
        score = risk_weight * risk + (1.0 - risk_weight) * diversity
        score[~remaining] = -np.inf
        next_idx = int(np.argmax(score))
        selected.append(next_idx)
        remaining[next_idx] = False
        new_dist = np.linalg.norm(features - features[next_idx], axis=1)
        min_dist = np.minimum(min_dist, new_dist)
    return np.asarray(selected, dtype=int)


def select_contrast_indices(pool: Sequence[CachedExample], budget: int) -> np.ndarray:
    if budget <= 0:
        return np.asarray([], dtype=int)
    budget = min(budget, len(pool))
    risk = np.asarray([example.scores["acst"] for example in pool], dtype=np.float32)
    effect = np.asarray([example.scores["effect_claim"] for example in pool], dtype=np.float32)

    n_high = max(1, budget // 2)
    n_control = max(1, budget // 4) if budget >= 4 else 0
    high = list(np.argsort(-risk)[:n_high])
    chosen = set(high)

    controls = []
    for idx in np.argsort(effect):
        if int(idx) not in chosen:
            controls.append(int(idx))
            chosen.add(int(idx))
        if len(controls) >= n_control:
            break

    remaining_budget = budget - len(high) - len(controls)
    diverse = []
    if remaining_budget > 0:
        feature_matrix = np.asarray([example.feature for example in pool], dtype=np.float32)
        feature_matrix = (
            feature_matrix - feature_matrix.mean(axis=0, keepdims=True)
        ) / (feature_matrix.std(axis=0, keepdims=True) + 1e-6)
        selected = list(chosen)
        if selected:
            min_dist = np.min(
                np.stack([np.linalg.norm(feature_matrix - feature_matrix[idx], axis=1) for idx in selected]),
                axis=0,
            )
        else:
            min_dist = np.ones(len(pool), dtype=np.float32)
        for _ in range(remaining_budget):
            score = min_dist.copy()
            for idx in chosen:
                score[idx] = -np.inf
            next_idx = int(np.argmax(score))
            diverse.append(next_idx)
            chosen.add(next_idx)
            min_dist = np.minimum(min_dist, np.linalg.norm(feature_matrix - feature_matrix[next_idx], axis=1))

    return np.asarray(high + controls + diverse, dtype=int)


def acquisition_feature_matrix(pool: Sequence[CachedExample]) -> np.ndarray:
    columns = [
        np.asarray([example.scores["forecast_error"] for example in pool], dtype=np.float32),
        np.asarray([example.scores["effect_claim"] for example in pool], dtype=np.float32),
        np.asarray([example.scores["acst"] for example in pool], dtype=np.float32),
        np.asarray([example.scores["repr_shift"] for example in pool], dtype=np.float32),
        strategy_scores(pool, "acst_product"),
        strategy_scores(pool, "bicd"),
    ]
    x = np.stack(columns, axis=1)
    return (x - x.mean(axis=0, keepdims=True)) / (x.std(axis=0, keepdims=True) + 1e-6)


def select_adaptive_bicd_indices(
    pool: Sequence[CachedExample],
    budget: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Sequential BICD with revealed false-claim labels after each probe."""
    if budget <= 0:
        return np.asarray([], dtype=int)
    budget = min(budget, len(pool))
    base_risk = strategy_scores(pool, "bicd")
    base_risk = normalize(base_risk)
    feature_matrix = np.asarray([example.feature for example in pool], dtype=np.float32)
    feature_matrix = (
        feature_matrix - feature_matrix.mean(axis=0, keepdims=True)
    ) / (feature_matrix.std(axis=0, keepdims=True) + 1e-6)
    acquisition_x = acquisition_feature_matrix(pool)
    false_y = np.asarray(
        [float(example.direct_metrics["false_intervention_claim"]) for example in pool],
        dtype=np.float32,
    )

    selected: List[int] = []
    remaining = np.ones(len(pool), dtype=bool)
    warmup = min(budget, max(4, budget // 4))
    random_warmup = min(max(2, warmup // 2), warmup)
    for idx in rng.permutation(len(pool))[:random_warmup]:
        selected.append(int(idx))
        remaining[int(idx)] = False
    while len(selected) < warmup:
        score = base_risk.copy()
        score[~remaining] = -np.inf
        idx = int(np.argmax(score))
        selected.append(idx)
        remaining[idx] = False

    if selected:
        min_dist = np.min(
            np.stack([np.linalg.norm(feature_matrix - feature_matrix[idx], axis=1) for idx in selected]),
            axis=0,
        )
    else:
        min_dist = np.ones(len(pool), dtype=np.float32)

    while len(selected) < budget:
        labels = false_y[selected]
        active_risk = base_risk.copy()
        if len(np.unique(labels)) > 1:
            try:
                from sklearn.linear_model import LogisticRegression
                from sklearn.pipeline import make_pipeline
                from sklearn.preprocessing import StandardScaler

                clf = make_pipeline(
                    StandardScaler(),
                    LogisticRegression(
                        C=1.0,
                        class_weight="balanced",
                        max_iter=1000,
                        random_state=0,
                    ),
                )
                clf.fit(acquisition_x[selected], labels.astype(int))
                active_risk = clf.predict_proba(acquisition_x)[:, 1].astype(np.float32)
            except Exception:
                active_risk = base_risk.copy()
        active_risk = normalize(active_risk)
        diversity = min_dist / (min_dist.max() + 1e-6)
        score = 0.50 * base_risk + 0.35 * active_risk + 0.15 * diversity
        score[~remaining] = -np.inf
        idx = int(np.argmax(score))
        selected.append(idx)
        remaining[idx] = False
        min_dist = np.minimum(min_dist, np.linalg.norm(feature_matrix - feature_matrix[idx], axis=1))

    return np.asarray(selected, dtype=int)


def aggregate(rows: Sequence[Dict[str, object]], keys: Sequence[str]) -> List[Dict[str, object]]:
    groups: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(tuple(row[key] for key in keys), []).append(row)

    out = []
    for group_key, items in sorted(groups.items()):
        record = {key: value for key, value in zip(keys, group_key)}
        record["n"] = len(items)
        for key in NUMERIC_KEYS:
            record[f"{key}_mean"] = float(mean(float(item[key]) for item in items))
        out.append(record)
    return out


def make_probe(
    probe_type: str,
    ridge: float,
    gate_threshold: float,
    gate_mode: str,
):
    if probe_type == "ridge":
        return RidgeProbe(ridge=ridge), "tcn_ridge_probe"
    if probe_type == "gated":
        return (
            GatedRidgeProbe(ridge=ridge, gate_threshold=gate_threshold, gate_mode=gate_mode),
            f"tcn_gated_{gate_mode}_probe",
        )
    raise ValueError(f"Unknown probe_type {probe_type!r}")


def make_curve_plot(curve: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    strategies = sorted({str(row["strategy"]) for row in curve})
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    for strategy in strategies:
        items = sorted([row for row in curve if row["strategy"] == strategy], key=lambda x: int(x["budget"]))
        budgets = [int(row["budget"]) for row in items]
        false_rates = [float(row["false_intervention_claim_mean"]) for row in items]
        intervention_errors = [float(row["intervention_error_mean"]) for row in items]
        axes[0].plot(budgets, false_rates, marker="o", linewidth=2, label=strategy)
        axes[1].plot(budgets, intervention_errors, marker="o", linewidth=2, label=strategy)
    axes[0].set_xlabel("Intervention labels used")
    axes[0].set_ylabel("False intervention claim rate")
    axes[1].set_xlabel("Intervention labels used")
    axes[1].set_ylabel("Counterfactual trajectory error")
    for ax in axes:
        ax.grid(alpha=0.18)
    axes[0].set_title("False claim budget curve")
    axes[1].set_title("Do-trajectory budget curve")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Active Causal Stress Testing budget curve", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def make_exposure_plot(exposure_curve: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    strategies = sorted({str(row["strategy"]) for row in exposure_curve})
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    for strategy in strategies:
        items = sorted([row for row in exposure_curve if row["strategy"] == strategy], key=lambda x: int(x["budget"]))
        budgets = [int(row["budget"]) for row in items]
        false_rates = [float(row["false_intervention_claim_mean"]) for row in items]
        effect_errors = [float(row["effect_error_mean"]) for row in items]
        axes[0].plot(budgets, false_rates, marker="o", linewidth=2, label=strategy)
        axes[1].plot(budgets, effect_errors, marker="o", linewidth=2, label=strategy)
    axes[0].set_xlabel("Selected intervention probes")
    axes[0].set_ylabel("False claim rate among selected probes")
    axes[1].set_xlabel("Selected intervention probes")
    axes[1].set_ylabel("Effect error among selected probes")
    for ax in axes:
        ax.grid(alpha=0.18)
    axes[0].set_title("False-claim exposure")
    axes[1].set_title("Effect-error exposure")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Active stress-test exposure curve", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    curve = payload["curve"]
    exposure_curve = payload["exposure_curve"]
    lines = [
        "# ACST Budget Curve Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        f"Pool examples: `{payload['training']['pool_examples']}`",
        f"Test examples: `{payload['training']['test_examples']}`",
        "",
        "## Curve",
        "",
        "| Strategy | Budget | N | ForecastError | InterventionError | EffectError | FalseClaimRate | GapRatio |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in sorted(curve, key=lambda x: (str(x["strategy"]), int(x["budget"]))):
        lines.append(
            "| {strategy} | {budget} | {n} | {forecast_error_mean:.4f} | "
            "{intervention_error_mean:.4f} | {effect_error_mean:.4f} | "
            "{false_intervention_claim_mean:.3f} | {gap_ratio_mean:.3f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Exposure Curve",
            "",
            "| Strategy | Budget | N | Selected FalseClaimRate | Selected EffectError | Selected GapRatio |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in sorted(exposure_curve, key=lambda x: (str(x["strategy"]), int(x["budget"]))):
        lines.append(
            "| {strategy} | {budget} | {n} | {false_intervention_claim_mean:.3f} | "
            "{effect_error_mean:.4f} | {gap_ratio_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="acst_budget_local")
    parser.add_argument("--train-seeds", default="0:80")
    parser.add_argument("--pool-seeds", default="0:80")
    parser.add_argument("--test-seeds", default="80:120")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--hidden", type=int, default=96)
    parser.add_argument("--levels", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=10.0)
    parser.add_argument("--probe-type", choices=["ridge", "gated"], default="ridge")
    parser.add_argument("--gate-threshold", type=float, default=0.50)
    parser.add_argument("--gate-mode", choices=["soft", "hard"], default="soft")
    parser.add_argument("--budgets", default="0,5,10,20,40,80,160,320")
    parser.add_argument("--strategies", default="random,forecast_error,effect_claim,acst")
    parser.add_argument("--random-repeats", type=int, default=3)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    train_seeds = parse_seeds(args.train_seeds)
    pool_seeds = parse_seeds(args.pool_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    budgets = parse_budgets(args.budgets)
    strategies = [x.strip() for x in args.strategies.split(",") if x.strip()]
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps, train_seeds, args.train_length, args.horizon, args.noise_scale, args.lag
    )
    tcn, train_losses = train_tcn(
        x=x_train,
        y=y_train,
        dim=y_train.shape[1],
        lag=args.lag,
        hidden=args.hidden,
        levels=args.levels,
        dropout=args.dropout,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        seed=args.seed,
        device=device,
    )

    pool_cache = cache_examples(
        tcn,
        traps,
        pool_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.include_trap_features,
    )
    test_cache = cache_examples(
        tcn,
        traps,
        test_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.include_trap_features,
    )

    pool_x = np.asarray([example.feature for example in pool_cache], dtype=np.float32)
    pool_y = np.asarray([example.true_delta for example in pool_cache], dtype=np.float32)

    rows: List[Dict[str, object]] = []
    exposure: List[Dict[str, object]] = []
    for strategy in strategies:
        repeats = args.random_repeats if strategy == "random" else 1
        for repeat in range(repeats):
            rng = np.random.default_rng(args.seed + 1009 * repeat)
            for budget in budgets:
                if budget == 0:
                    rows.extend(direct_rows(test_cache, strategy, repeat))
                    continue
                selected = select_indices(pool_cache, strategy, budget, rng)
                exposure.extend(exposure_rows(pool_cache, selected, strategy, budget, repeat))
                probe, model_name = make_probe(
                    args.probe_type,
                    args.probe_ridge,
                    args.gate_threshold,
                    args.gate_mode,
                )
                probe.fit(pool_x[selected], pool_y[selected])
                rows.extend(evaluate_probe_on_cache(probe, test_cache, strategy, budget, repeat, model_name))

    curve = aggregate(rows, ["strategy", "budget"])
    curve_by_trap = aggregate(rows, ["strategy", "budget", "trap"])
    exposure_curve = aggregate(exposure, ["strategy", "budget"])
    exposure_by_trap = aggregate(exposure, ["strategy", "budget", "trap"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "pool_seeds": pool_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "lag": args.lag,
            "hidden": args.hidden,
            "levels": args.levels,
            "dropout": args.dropout,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "weight_decay": args.weight_decay,
            "probe_ridge": args.probe_ridge,
            "probe_type": args.probe_type,
            "gate_threshold": args.gate_threshold,
            "gate_mode": args.gate_mode,
            "budgets": budgets,
            "strategies": strategies,
            "random_repeats": args.random_repeats,
            "include_trap_features": args.include_trap_features,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "pool_examples": int(len(pool_cache)),
            "test_examples": int(len(test_cache)),
            "probe_feature_dim": int(pool_x.shape[1]),
        },
        "rows": rows,
        "exposure_rows": exposure,
        "curve": curve,
        "curve_by_trap": curve_by_trap,
        "exposure_curve": exposure_curve,
        "exposure_by_trap": exposure_by_trap,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    curve_path = asset_dir / f"table_{args.run_id}_curve.csv"
    trap_path = asset_dir / f"table_{args.run_id}_curve_by_trap.csv"
    exposure_path = asset_dir / f"table_{args.run_id}_exposure_curve.csv"
    exposure_trap_path = asset_dir / f"table_{args.run_id}_exposure_by_trap.csv"
    fig_path = asset_dir / f"figure_{args.run_id}_budget_curve.png"
    exposure_fig_path = asset_dir / f"figure_{args.run_id}_exposure_curve.png"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(
        curve,
        curve_path,
        [
            "strategy",
            "budget",
            "n",
            "forecast_error_mean",
            "intervention_error_mean",
            "effect_error_mean",
            "false_intervention_claim_mean",
            "forecast_intervention_gap_raw_mean",
            "gap_ratio_mean",
        ],
    )
    write_csv(
        curve_by_trap,
        trap_path,
        [
            "strategy",
            "budget",
            "trap",
            "n",
            "forecast_error_mean",
            "intervention_error_mean",
            "effect_error_mean",
            "false_intervention_claim_mean",
            "forecast_intervention_gap_raw_mean",
            "gap_ratio_mean",
        ],
    )
    write_csv(
        exposure_curve,
        exposure_path,
        [
            "strategy",
            "budget",
            "n",
            "forecast_error_mean",
            "intervention_error_mean",
            "effect_error_mean",
            "false_intervention_claim_mean",
            "forecast_intervention_gap_raw_mean",
            "gap_ratio_mean",
        ],
    )
    write_csv(
        exposure_by_trap,
        exposure_trap_path,
        [
            "strategy",
            "budget",
            "trap",
            "n",
            "forecast_error_mean",
            "intervention_error_mean",
            "effect_error_mean",
            "false_intervention_claim_mean",
            "forecast_intervention_gap_raw_mean",
            "gap_ratio_mean",
        ],
    )
    make_curve_plot(curve, fig_path)
    make_exposure_plot(exposure_curve, exposure_fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {curve_path}")
    print(f"Wrote {trap_path}")
    print(f"Wrote {exposure_path}")
    print(f"Wrote {exposure_trap_path}")
    print(f"Wrote {fig_path}")
    print(f"Wrote {exposure_fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
