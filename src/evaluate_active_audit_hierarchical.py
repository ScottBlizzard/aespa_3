from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np

from active_search_ens import ens_order, fit_binary_posterior
from evaluate_acst_budget import (
    CachedExample,
    cache_examples,
    make_probe,
    parse_budgets,
    strategy_scores,
    write_csv,
)
from evaluate_discovery_repair_oracles import (
    distribution_summary,
    evaluate_probe_on_cache_batched,
    false_mask,
    grouped_indices,
    normalized_entropy,
    selection_order as oracle_selection_order,
    shuffled_round_robin,
    standardized_features,
    validate_disjoint_sets,
)
from evaluate_representation_probe import (
    build_observational_training_set,
    parse_seeds,
    resolve_device,
    train_tcn,
)
from fi_bench import TRAP_NAMES
from information_constrained_search import (
    aoptimal_order,
    information_constrained_order,
    pca_information_features,
)
from metrics import evaluate_predictions
from radius_constrained_search import (
    radius_constrained_order,
    radius_support_order,
    squared_distances,
    standardize_coverage,
)
from risk_constrained_audit import risk_constrained_order, split_by_seed
from uncertainty_coverage_herding import uncertainty_coverage_order


DEFAULT_STRATEGIES = (
    "random_population",
    "stratified_population",
    "effect_claim",
    "claim_margin",
    "bicd",
    "posterior_search",
    "ens",
    "posterior_uncertainty",
    "posterior_diverse",
    "kcenter",
    "dual_stream_s25",
    "dual_stream_s50",
    "dual_stream_s75",
    "repair_greedy",
    "rcaa_r02",
    "rcaa_r05",
    "rcaa_r10",
    "repair_greedy_worst",
    "drcaa_r02",
    "drcaa_r05",
    "drcaa_r10",
    "aoptimal",
    "icas_f105",
    "icas_f125",
    "icas_f150",
    "oracle_false_random",
    "oracle_false_diverse",
)

STOCHASTIC_STRATEGIES = {
    "random_population",
    "stratified_population",
    "dual_stream_s25",
    "dual_stream_s50",
    "dual_stream_s75",
    "oracle_false_random",
    "oracle_false_diverse",
}


@dataclass
class SelectionTrajectory:
    order: List[int]
    propensities: List[float]
    streams: List[str]


def parse_seed_blocks(spec: str) -> List[List[int]]:
    blocks = [parse_seeds(value.strip()) for value in spec.split(";") if value.strip()]
    if not blocks:
        raise ValueError("At least one pool seed block is required")
    return blocks


def acquisition_features(examples: Sequence[CachedExample]) -> np.ndarray:
    return np.stack(
        [
            np.asarray([example.scores["effect_claim"] for example in examples]),
            np.asarray([example.scores["forecast_error"] for example in examples]),
            np.asarray([example.scores["repr_shift"] for example in examples]),
            np.asarray([example.scores["acst"] for example in examples]),
        ],
        axis=1,
    ).astype(np.float32)


def repair_acquisition_features(examples: Sequence[CachedExample]) -> np.ndarray:
    """Observable intervention descriptors used by the RCAA effect surrogate."""
    return np.stack(
        [
            np.asarray([example.direct_metrics["pred_effect"] for example in examples]),
            np.asarray([example.scores["effect_claim"] for example in examples]),
            np.asarray([example.scores["forecast_error"] for example in examples]),
            np.asarray([example.scores["repr_shift"] for example in examples]),
            np.asarray([example.scores["acst"] for example in examples]),
            np.asarray([example.instance.intervention.value for example in examples]),
            np.asarray([example.instance.intervention.target for example in examples]),
            np.asarray([example.instance.intervention.outcome for example in examples]),
        ],
        axis=1,
    ).astype(np.float32)


def fit_failure_posterior(dev_cache: Sequence[CachedExample]):
    labels = false_mask(dev_cache).astype(int)
    return fit_binary_posterior(acquisition_features(dev_cache), labels)


def ens_trajectory(
    pool: Sequence[CachedExample],
    dev_cache: Sequence[CachedExample],
    budget: int,
    candidate_limit: int,
    neighbors: int,
    prior: float,
) -> SelectionTrajectory:
    order = ens_order(
        acquisition_features(dev_cache),
        false_mask(dev_cache).astype(int),
        acquisition_features(pool),
        false_mask(pool).astype(int),
        budget,
        candidate_limit,
        neighbors,
        prior,
    )
    return SelectionTrajectory(order, [1.0] * len(order), ["ens"] * len(order))


def parse_rcaa_risk_slack(strategy: str) -> float:
    prefix = "drcaa_r" if strategy.startswith("drcaa_r") else "rcaa_r"
    if not strategy.startswith(prefix):
        raise ValueError(f"Not an RCAA strategy: {strategy!r}")
    suffix = strategy.removeprefix(prefix)
    if not suffix.isdigit():
        raise ValueError(f"Invalid RCAA risk slack: {strategy!r}")
    return int(suffix) / 100.0


def rcaa_trajectory(
    pool: Sequence[CachedExample],
    dev_cache: Sequence[CachedExample],
    budget: int,
    strategy: str,
    ens_neighbors: int,
    ens_prior: float,
    effect_neighbors: int,
    effect_ridge: float,
) -> SelectionTrajectory:
    fit_indices, risk_indices = split_by_seed(dev_cache)
    worst_group = strategy == "repair_greedy_worst" or strategy.startswith("drcaa_r")
    result = risk_constrained_order(
        acquisition_features(dev_cache),
        repair_acquisition_features(dev_cache),
        false_mask(dev_cache).astype(int),
        np.asarray([example.direct_metrics["true_effect"] for example in dev_cache]),
        fit_indices,
        risk_indices,
        acquisition_features(pool),
        repair_acquisition_features(pool),
        false_mask(pool).astype(int),
        np.asarray([example.direct_metrics["true_effect"] for example in pool]),
        budget,
        risk_slack=(
            0.0
            if strategy in {"repair_greedy", "repair_greedy_worst"}
            else parse_rcaa_risk_slack(strategy)
        ),
        ens_neighbors=ens_neighbors,
        ens_prior=ens_prior,
        effect_neighbors=effect_neighbors,
        effect_ridge=effect_ridge,
        repair_only=strategy in {"repair_greedy", "repair_greedy_worst"},
        development_outcomes=np.asarray([example.true_delta for example in dev_cache]),
        pool_outcomes=np.asarray([example.true_delta for example in pool]),
        risk_mode="worst_group" if worst_group else "mean_false",
    )
    return SelectionTrajectory(
        result.order,
        [1.0] * len(result.order),
        result.streams,
    )


def parse_icas_factor(strategy: str) -> float:
    if not strategy.startswith("icas_f"):
        raise ValueError(f"Not an ICAS strategy: {strategy!r}")
    suffix = strategy.removeprefix("icas_f")
    if not suffix.isdigit():
        raise ValueError(f"Invalid ICAS certificate factor: {strategy!r}")
    return int(suffix) / 100.0


def parse_rcas_factor(strategy: str) -> float:
    if not strategy.startswith("rcas_f"):
        raise ValueError(f"Not an RCAS strategy: {strategy!r}")
    suffix = strategy.removeprefix("rcas_f")
    if not suffix.isdigit():
        raise ValueError(f"Invalid RCAS certificate factor: {strategy!r}")
    return int(suffix) / 100.0


def information_trajectory(
    pool: Sequence[CachedExample],
    dev_cache: Sequence[CachedExample],
    budget: int,
    strategy: str,
    components: int,
    information_ridge: float,
    ens_neighbors: int,
    ens_prior: float,
) -> SelectionTrajectory:
    dev_full = np.asarray([example.feature for example in dev_cache], dtype=np.float64)
    pool_full = np.asarray([example.feature for example in pool], dtype=np.float64)
    dev_information, pool_information = pca_information_features(
        dev_full,
        pool_full,
        repair_acquisition_features(dev_cache),
        repair_acquisition_features(pool),
        components,
    )
    if strategy == "aoptimal":
        order, _ = aoptimal_order(dev_information, pool_information, information_ridge)
        return SelectionTrajectory(order, [1.0] * len(order), ["aoptimal"] * len(order))
    result = information_constrained_order(
        acquisition_features(dev_cache),
        false_mask(dev_cache).astype(int),
        dev_information,
        acquisition_features(pool),
        false_mask(pool).astype(int),
        pool_information,
        budget,
        parse_icas_factor(strategy),
        information_ridge,
        ens_neighbors,
        ens_prior,
    )
    return SelectionTrajectory(result.order, [1.0] * len(result.order), result.streams)


def radius_trajectory(
    pool: Sequence[CachedExample],
    dev_cache: Sequence[CachedExample],
    budget: int,
    strategy: str,
    components: int,
    ens_neighbors: int,
    ens_prior: float,
) -> SelectionTrajectory:
    dev_full = np.asarray([example.feature for example in dev_cache], dtype=np.float64)
    pool_full = np.asarray([example.feature for example in pool], dtype=np.float64)
    dev_coverage, pool_coverage = pca_information_features(
        dev_full,
        pool_full,
        repair_acquisition_features(dev_cache),
        repair_acquisition_features(pool),
        components,
    )
    # The final information-basis coordinate is a constant intercept and carries
    # no geometric coverage information.
    dev_coverage = dev_coverage[:, :-1]
    pool_coverage = pool_coverage[:, :-1]
    if strategy == "radius_support":
        order, _ = radius_support_order(dev_coverage, pool_coverage)
        return SelectionTrajectory(
            order, [1.0] * len(order), ["radius_support"] * len(order)
        )
    result = radius_constrained_order(
        acquisition_features(dev_cache),
        false_mask(dev_cache).astype(int),
        dev_coverage,
        acquisition_features(pool),
        false_mask(pool).astype(int),
        pool_coverage,
        budget,
        certificate_factor=parse_rcas_factor(strategy),
        ens_neighbors=ens_neighbors,
        ens_prior=ens_prior,
    )
    return SelectionTrajectory(
        result.order, [1.0] * len(result.order), result.streams
    )


def radius_readout_features(
    development: Sequence[CachedExample],
    target: Sequence[CachedExample],
    components: int,
) -> tuple[np.ndarray, np.ndarray]:
    dev_full = np.asarray([example.feature for example in development], dtype=np.float64)
    target_full = np.asarray([example.feature for example in target], dtype=np.float64)
    dev_information, target_information = pca_information_features(
        dev_full,
        target_full,
        repair_acquisition_features(development),
        repair_acquisition_features(target),
        components,
    )
    return standardize_coverage(
        dev_information[:, :-1], target_information[:, :-1]
    )


def radius_nearest_neighbor_metrics(
    pool_features: np.ndarray,
    pool_outcomes: np.ndarray,
    selected: Sequence[int],
    test_features: np.ndarray,
    test_cache: Sequence[CachedExample],
) -> Dict[str, float]:
    selected_indices = np.asarray(selected, dtype=int)
    nearest = np.argmin(
        squared_distances(test_features, pool_features[selected_indices]), axis=1
    )
    predicted_deltas = pool_outcomes[selected_indices[nearest]]
    rows: List[Dict[str, float]] = []
    for example, predicted_delta in zip(test_cache, predicted_deltas):
        forecast_do = example.forecast_obs.copy()
        outcome = example.instance.intervention.outcome
        forecast_do[:, outcome] = example.forecast_obs[:, outcome] + predicted_delta
        rows.append(evaluate_predictions(example.instance, example.forecast_obs, forecast_do))
    return {
        "radius_nn_repair_false_claim_rate": float(
            np.mean([row["false_intervention_claim"] for row in rows])
        ),
        "radius_nn_repair_intervention_error": float(
            np.mean([row["intervention_error"] for row in rows])
        ),
        "radius_nn_repair_effect_error": float(
            np.mean([row["effect_error"] for row in rows])
        ),
    }


def herding_trajectory(
    pool: Sequence[CachedExample],
    dev_cache: Sequence[CachedExample],
    strategy: str,
    components: int,
    ens_neighbors: int,
    ens_prior: float,
) -> SelectionTrajectory:
    dev_full = np.asarray([example.feature for example in dev_cache], dtype=np.float64)
    pool_full = np.asarray([example.feature for example in pool], dtype=np.float64)
    dev_coverage, pool_coverage = pca_information_features(
        dev_full,
        pool_full,
        repair_acquisition_features(dev_cache),
        repair_acquisition_features(pool),
        components,
    )
    mode = "uncertainty" if strategy == "uncertainty_herding" else "failure_mass"
    result = uncertainty_coverage_order(
        acquisition_features(dev_cache),
        false_mask(dev_cache).astype(int),
        dev_coverage[:, :-1],
        acquisition_features(pool),
        pool_coverage[:, :-1],
        mode=mode,
        neighbors=ens_neighbors,
        prior=ens_prior,
    )
    return SelectionTrajectory(
        result.order,
        [1.0] * len(result.order),
        [strategy] * len(result.order),
    )


def deterministic_kcenter_order(features: np.ndarray) -> List[int]:
    center = features.mean(axis=0, keepdims=True)
    selected = [int(np.argmax(np.linalg.norm(features - center, axis=1)))]
    remaining = np.ones(len(features), dtype=bool)
    remaining[selected[0]] = False
    min_distance = np.linalg.norm(features - features[selected[0]], axis=1)
    while remaining.any():
        score = min_distance.copy()
        score[~remaining] = -np.inf
        idx = int(np.argmax(score))
        selected.append(idx)
        remaining[idx] = False
        min_distance = np.minimum(
            min_distance, np.linalg.norm(features - features[idx], axis=1)
        )
    return selected


def posterior_diverse_order(pool: Sequence[CachedExample], posterior: np.ndarray) -> List[int]:
    features = standardized_features(pool)
    selected = [int(np.argmax(posterior))]
    remaining = np.ones(len(pool), dtype=bool)
    remaining[selected[0]] = False
    min_distance = np.linalg.norm(features - features[selected[0]], axis=1)
    while remaining.any():
        diversity = min_distance / (min_distance.max() + 1e-6)
        score = 0.70 * posterior + 0.30 * diversity
        score[~remaining] = -np.inf
        idx = int(np.argmax(score))
        selected.append(idx)
        remaining[idx] = False
        min_distance = np.minimum(
            min_distance, np.linalg.norm(features - features[idx], axis=1)
        )
    return selected


def dual_stream_trajectory(
    pool: Sequence[CachedExample],
    posterior: np.ndarray,
    rng: np.random.Generator,
    search_probability: float,
    uniform_probability: float,
) -> SelectionTrajectory:
    if not 0.0 <= search_probability <= 1.0:
        raise ValueError("search_probability must be in [0, 1]")
    if not 0.0 < uniform_probability <= 1.0:
        raise ValueError("uniform_probability must be in (0, 1]")

    features = standardized_features(pool)
    center = features.mean(axis=0, keepdims=True)
    remaining = np.ones(len(pool), dtype=bool)
    min_distance = np.full(len(pool), np.inf, dtype=np.float64)
    order: List[int] = []
    propensities: List[float] = []
    streams: List[str] = []

    while remaining.any():
        candidate_indices = np.flatnonzero(remaining)
        search_top = int(candidate_indices[np.argmax(posterior[candidate_indices])])
        if order:
            support_top = int(candidate_indices[np.argmax(min_distance[candidate_indices])])
        else:
            center_distance = np.linalg.norm(features[candidate_indices] - center, axis=1)
            support_top = int(candidate_indices[np.argmax(center_distance)])

        branch = float(rng.random())
        if branch < uniform_probability:
            chosen = int(rng.choice(candidate_indices))
            stream = "uniform"
        elif float(rng.random()) < search_probability:
            chosen = search_top
            stream = "search"
        else:
            chosen = support_top
            stream = "support"

        propensity = uniform_probability / len(candidate_indices)
        if chosen == search_top:
            propensity += (1.0 - uniform_probability) * search_probability
        if chosen == support_top:
            propensity += (1.0 - uniform_probability) * (1.0 - search_probability)

        order.append(chosen)
        propensities.append(float(propensity))
        streams.append(stream)
        remaining[chosen] = False
        distance = np.linalg.norm(features - features[chosen], axis=1)
        min_distance = np.minimum(min_distance, distance)

    return SelectionTrajectory(order, propensities, streams)


def selection_trajectory(
    pool: Sequence[CachedExample],
    strategy: str,
    posterior: np.ndarray,
    rng: np.random.Generator,
    dual_uniform_probability: float,
) -> SelectionTrajectory:
    if strategy.startswith("dual_stream_s"):
        try:
            search_probability = int(strategy.removeprefix("dual_stream_s")) / 100.0
        except ValueError as exc:
            raise ValueError(f"Invalid dual-stream strategy {strategy!r}") from exc
        return dual_stream_trajectory(
            pool,
            posterior,
            rng,
            search_probability,
            dual_uniform_probability,
        )
    order = selection_order(pool, strategy, posterior, rng)
    return SelectionTrajectory(order, [1.0] * len(order), [strategy] * len(order))


def selection_order(
    pool: Sequence[CachedExample],
    strategy: str,
    posterior: np.ndarray,
    rng: np.random.Generator,
) -> List[int]:
    all_indices = np.arange(len(pool), dtype=int)
    if strategy == "random_population":
        return [int(idx) for idx in rng.permutation(all_indices)]
    if strategy == "stratified_population":
        return shuffled_round_robin(grouped_indices(pool, all_indices), rng)
    if strategy in {"effect_claim", "claim_margin", "bicd"}:
        return [int(idx) for idx in np.argsort(-strategy_scores(pool, strategy))]
    if strategy == "posterior_search":
        return [int(idx) for idx in np.argsort(-posterior)]
    if strategy == "posterior_uncertainty":
        return [int(idx) for idx in np.argsort(np.abs(posterior - 0.5))]
    if strategy == "posterior_diverse":
        return posterior_diverse_order(pool, posterior)
    if strategy == "kcenter":
        features = standardized_features(pool)
        # Random rotation of candidate rows gives repeated, valid k-center starts.
        permutation = rng.permutation(len(pool))
        local_order = deterministic_kcenter_order(features[permutation])
        return [int(permutation[idx]) for idx in local_order]
    if strategy in {"oracle_false_random", "oracle_false_diverse"}:
        return oracle_selection_order(pool, strategy, rng)
    raise ValueError(f"Unknown N29 strategy {strategy!r}")


def repair_training_view(
    selected: Sequence[int],
    propensities: Sequence[float],
    streams: Sequence[str],
    mode: str,
    max_inverse_weight: float,
) -> tuple[List[int], np.ndarray | None, float, bool]:
    positions = np.arange(len(selected), dtype=int)
    fallback = False
    if mode == "support_only":
        positions = np.asarray(
            [index for index, stream in enumerate(streams) if stream != "search"],
            dtype=int,
        )
        if not len(positions):
            positions = np.asarray([0], dtype=int)
            fallback = True
        weights = np.ones(len(positions), dtype=np.float64)
    elif mode == "unweighted":
        weights = np.ones(len(positions), dtype=np.float64)
    elif mode in {"ipw", "clipped_ipw"}:
        weights = 1.0 / np.asarray(propensities, dtype=np.float64)
        if mode == "clipped_ipw":
            if max_inverse_weight <= 0:
                raise ValueError("max_inverse_weight must be positive")
            weights = np.minimum(weights, max_inverse_weight)
    else:
        raise ValueError(f"Unknown dual repair mode {mode!r}")

    ess = float(weights.sum() ** 2 / np.square(weights).sum())
    sample_weight = None if mode in {"unweighted", "support_only"} else weights / weights.mean()
    training_indices = [int(selected[index]) for index in positions]
    return training_indices, sample_weight, ess, fallback


def summarize_record(
    pool: Sequence[CachedExample],
    selected: Sequence[int],
    propensities: Sequence[float],
    streams: Sequence[str],
    repair_rows: Sequence[Dict[str, object]],
    strategy: str,
    budget: int,
    repeat: int,
    model_seed: int,
    pool_id: int,
    repair_training_size: int,
    repair_weight_ess: float,
    support_fallback: bool,
) -> Dict[str, object]:
    selected_examples = [pool[int(idx)] for idx in selected]
    selected_false = np.asarray(
        [float(example.direct_metrics["false_intervention_claim"]) for example in selected_examples]
    )
    counts: Dict[str, int] = defaultdict(int)
    false_counts: Dict[str, int] = defaultdict(int)
    for example in selected_examples:
        counts[example.instance.trap] += 1
        if bool(example.direct_metrics["false_intervention_claim"]):
            false_counts[example.instance.trap] += 1
    discoveries = int(selected_false.sum())
    inverse_propensity = 1.0 / np.asarray(propensities, dtype=np.float64)
    effective_sample_size = float(
        inverse_propensity.sum() ** 2 / np.square(inverse_propensity).sum()
    )
    stream_counts: Dict[str, int] = defaultdict(int)
    for stream in streams:
        stream_counts[stream] += 1
    return {
        "model_seed": model_seed,
        "pool_id": pool_id,
        "strategy": strategy,
        "budget": budget,
        "repeat": repeat,
        "discoveries": discoveries,
        "discovery_regret": min(budget, int(false_mask(pool).sum())) - discoveries,
        "selected_false_rate": float(selected_false.mean()),
        "distinct_traps": len(counts),
        "trap_entropy": normalized_entropy(counts),
        "false_trap_entropy": normalized_entropy(false_counts),
        "selected_effect_error_mean": float(
            np.mean([float(example.direct_metrics["effect_error"]) for example in selected_examples])
        ),
        "selected_abs_true_effect_mean": float(
            np.mean([abs(float(example.direct_metrics["true_effect"])) for example in selected_examples])
        ),
        "query_propensity_mean": float(np.mean(propensities)),
        "inverse_propensity_ess": effective_sample_size,
        "repair_training_size": repair_training_size,
        "repair_weight_ess": repair_weight_ess,
        "support_fallback": support_fallback,
        "repair_false_claim_rate": float(
            np.mean([float(row["false_intervention_claim"]) for row in repair_rows])
        ),
        "repair_intervention_error": float(
            np.mean([float(row["intervention_error"]) for row in repair_rows])
        ),
        "repair_effect_error": float(
            np.mean([float(row["effect_error"]) for row in repair_rows])
        ),
        "trap_counts": json.dumps(dict(sorted(counts.items())), sort_keys=True),
        "false_trap_counts": json.dumps(dict(sorted(false_counts.items())), sort_keys=True),
        "stream_counts": json.dumps(dict(sorted(stream_counts.items())), sort_keys=True),
    }


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# N29 Hierarchical Active-Audit Evaluation",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Model seed: `{payload['config']['model_seed']}`",
        f"Audit pools: `{len(payload['config']['pool_seed_blocks'])}`",
        "",
        "| Strategy | B | N | Discoveries | DiscoveryRegret | RepairFalse | RepairDoError |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["distribution"]:
        lines.append(
            "| {strategy} | {budget} | {repeats} | {discoveries_mean:.2f} | "
            "{discovery_regret_mean:.2f} | {repair_false_claim_rate_mean:.3f} | "
            "{repair_intervention_error_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def hierarchical_distribution(records: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    base = distribution_summary(records)
    grouped_records: Dict[tuple, List[Dict[str, object]]] = defaultdict(list)
    for record in records:
        grouped_records[(record["strategy"], record["budget"])].append(record)
    for row in base:
        items = grouped_records[(row["strategy"], row["budget"])]
        regrets = np.asarray([float(item["discovery_regret"]) for item in items])
        row["discovery_regret_mean"] = float(regrets.mean())
        row["discovery_regret_std"] = float(regrets.std(ddof=1)) if len(regrets) > 1 else 0.0
    return base


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="active_audit_hierarchical_local")
    parser.add_argument("--train-seeds", default="0:40")
    parser.add_argument("--dev-seeds", default="80:100")
    parser.add_argument("--pool-seed-blocks", default="200:220;240:260")
    parser.add_argument("--pool-id-offset", type=int, default=0)
    parser.add_argument("--test-seeds", default="1000:1040")
    parser.add_argument("--model-seed", type=int, default=0)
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
    parser.add_argument("--probe-type", choices=["ridge", "gated"], default="gated")
    parser.add_argument("--gate-threshold", type=float, default=0.50)
    parser.add_argument("--gate-mode", choices=["soft", "hard"], default="soft")
    parser.add_argument("--budgets", default="5,10,20,40,80")
    parser.add_argument("--strategies", default=",".join(DEFAULT_STRATEGIES))
    parser.add_argument("--stochastic-repeats", type=int, default=10)
    parser.add_argument("--dual-uniform-probability", type=float, default=0.20)
    parser.add_argument(
        "--dual-weight-modes",
        default="ipw",
        help="Comma-separated: ipw,clipped_ipw,unweighted,support_only",
    )
    parser.add_argument("--dual-max-inverse-weight", type=float, default=10.0)
    parser.add_argument(
        "--ens-candidate-limit",
        type=int,
        default=0,
        help="0 evaluates every candidate; positive values screen by current posterior.",
    )
    parser.add_argument("--ens-neighbors", type=int, default=25)
    parser.add_argument("--ens-prior", type=float, default=1.0)
    parser.add_argument("--rcaa-effect-neighbors", type=int, default=15)
    parser.add_argument("--rcaa-effect-ridge", type=float, default=1.0)
    parser.add_argument("--icas-components", type=int, default=12)
    parser.add_argument("--icas-information-ridge", type=float, default=10.0)
    parser.add_argument("--radius-nn-readout", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    train_seeds = parse_seeds(args.train_seeds)
    dev_seeds = parse_seeds(args.dev_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    pool_blocks = parse_seed_blocks(args.pool_seed_blocks)
    named_sets: Dict[str, Sequence[int]] = {
        "train": train_seeds,
        "dev": dev_seeds,
        "test": test_seeds,
    }
    for local_pool_id, block in enumerate(pool_blocks):
        pool_id = args.pool_id_offset + local_pool_id
        named_sets[f"pool_{pool_id}"] = block
    validate_disjoint_sets(named_sets)

    traps = [value.strip() for value in args.traps.split(",") if value.strip()]
    budgets = sorted(parse_budgets(args.budgets))
    strategies = [value.strip() for value in args.strategies.split(",") if value.strip()]
    dual_weight_modes = [
        value.strip() for value in args.dual_weight_modes.split(",") if value.strip()
    ]
    valid_weight_modes = {"ipw", "clipped_ipw", "unweighted", "support_only"}
    if not dual_weight_modes or not set(dual_weight_modes).issubset(valid_weight_modes):
        raise ValueError(f"Invalid dual weight modes: {dual_weight_modes}")
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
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
        seed=args.model_seed,
        device=device,
    )
    dev_cache = cache_examples(
        tcn, traps, dev_seeds, args.train_length, args.horizon, args.noise_scale, False
    )
    test_cache = cache_examples(
        tcn, traps, test_seeds, args.train_length, args.horizon, args.noise_scale, False
    )
    posterior_model = fit_failure_posterior(dev_cache)

    records: List[Dict[str, object]] = []
    pool_metadata: List[Dict[str, object]] = []
    for local_pool_id, pool_seeds in enumerate(pool_blocks):
        pool_id = args.pool_id_offset + local_pool_id
        pool = cache_examples(
            tcn, traps, pool_seeds, args.train_length, args.horizon, args.noise_scale, False
        )
        pool_x = np.asarray([example.feature for example in pool], dtype=np.float32)
        pool_y = np.asarray([example.true_delta for example in pool], dtype=np.float32)
        if args.radius_nn_readout:
            _dev_radius, pool_radius = radius_readout_features(
                dev_cache, pool, args.icas_components
            )
            _dev_radius, test_radius = radius_readout_features(
                dev_cache, test_cache, args.icas_components
            )
        posterior = posterior_model.predict_proba(acquisition_features(pool))[:, 1]
        pool_metadata.append(
            {
                "pool_id": pool_id,
                "seeds": pool_seeds,
                "examples": len(pool),
                "false_claims": int(false_mask(pool).sum()),
            }
        )

        for strategy_index, strategy in enumerate(strategies):
            repeats = args.stochastic_repeats if strategy in STOCHASTIC_STRATEGIES else 1
            for repeat in range(repeats):
                rng = np.random.default_rng(
                    args.model_seed * 1_000_003
                    + pool_id * 100_003
                    + strategy_index * 7_919
                    + repeat * 1_009
                )
                if strategy == "ens":
                    budget_trajectories = [
                        (
                            budget,
                            ens_trajectory(
                                pool,
                                dev_cache,
                                budget,
                                args.ens_candidate_limit,
                                args.ens_neighbors,
                                args.ens_prior,
                            ),
                        )
                        for budget in budgets
                    ]
                elif (
                    strategy in {"repair_greedy", "repair_greedy_worst"}
                    or strategy.startswith("rcaa_r")
                    or strategy.startswith("drcaa_r")
                ):
                    budget_trajectories = [
                        (
                            budget,
                            rcaa_trajectory(
                                pool,
                                dev_cache,
                                budget,
                                strategy,
                                args.ens_neighbors,
                                args.ens_prior,
                                args.rcaa_effect_neighbors,
                                args.rcaa_effect_ridge,
                            ),
                        )
                        for budget in budgets
                    ]
                elif (
                    strategy in {"aoptimal", "radius_support"}
                    or strategy.startswith("icas_f")
                    or strategy.startswith("rcas_f")
                ):
                    if strategy == "aoptimal":
                        trajectory = information_trajectory(
                            pool,
                            dev_cache,
                            max(budgets),
                            strategy,
                            args.icas_components,
                            args.icas_information_ridge,
                            args.ens_neighbors,
                            args.ens_prior,
                        )
                        budget_trajectories = [(budget, trajectory) for budget in budgets]
                    elif strategy == "radius_support":
                        trajectory = radius_trajectory(
                            pool,
                            dev_cache,
                            max(budgets),
                            strategy,
                            args.icas_components,
                            args.ens_neighbors,
                            args.ens_prior,
                        )
                        budget_trajectories = [(budget, trajectory) for budget in budgets]
                    elif strategy.startswith("rcas_f"):
                        budget_trajectories = [
                            (
                                budget,
                                radius_trajectory(
                                    pool,
                                    dev_cache,
                                    budget,
                                    strategy,
                                    args.icas_components,
                                    args.ens_neighbors,
                                    args.ens_prior,
                                ),
                            )
                            for budget in budgets
                        ]
                    else:
                        budget_trajectories = [
                            (
                                budget,
                                information_trajectory(
                                    pool,
                                    dev_cache,
                                    budget,
                                    strategy,
                                    args.icas_components,
                                    args.icas_information_ridge,
                                    args.ens_neighbors,
                                    args.ens_prior,
                                ),
                            )
                            for budget in budgets
                        ]
                elif strategy in {"uncertainty_herding", "failure_mass_herding"}:
                    trajectory = herding_trajectory(
                        pool,
                        dev_cache,
                        strategy,
                        args.icas_components,
                        args.ens_neighbors,
                        args.ens_prior,
                    )
                    budget_trajectories = [(budget, trajectory) for budget in budgets]
                else:
                    trajectory = selection_trajectory(
                        pool,
                        strategy,
                        posterior,
                        rng,
                        args.dual_uniform_probability,
                    )
                    budget_trajectories = [(budget, trajectory) for budget in budgets]
                repair_modes = (
                    dual_weight_modes if strategy.startswith("dual_stream_s") else ["unweighted"]
                )
                for repair_mode in repair_modes:
                    reported_strategy = (
                        f"{strategy}_{repair_mode}"
                        if strategy.startswith("dual_stream_s")
                        else strategy
                    )
                    for budget, trajectory in budget_trajectories:
                        order = trajectory.order
                        if len(order) != len(pool) or len(set(order)) != len(pool):
                            raise RuntimeError(f"{strategy} did not return a pool permutation")
                        selected = order[: min(budget, len(order))]
                        propensities = trajectory.propensities[: len(selected)]
                        streams = trajectory.streams[: len(selected)]
                        if strategy.startswith("dual_stream_s"):
                            training_selected, sample_weight, weight_ess, fallback = (
                                repair_training_view(
                                    selected,
                                    propensities,
                                    streams,
                                    repair_mode,
                                    args.dual_max_inverse_weight,
                                )
                            )
                        else:
                            training_selected = selected
                            sample_weight = None
                            weight_ess = float(len(selected))
                            fallback = False
                        probe, model_name = make_probe(
                            args.probe_type,
                            args.probe_ridge,
                            args.gate_threshold,
                            args.gate_mode,
                        )
                        probe.fit(
                            pool_x[training_selected],
                            pool_y[training_selected],
                            sample_weight=sample_weight,
                        )
                        repair_rows = evaluate_probe_on_cache_batched(
                            probe,
                            test_cache,
                            reported_strategy,
                            budget,
                            repeat,
                            model_name,
                        )
                        record = summarize_record(
                            pool,
                            selected,
                            propensities,
                            streams,
                            repair_rows,
                            reported_strategy,
                            budget,
                            repeat,
                            args.model_seed,
                            pool_id,
                            len(training_selected),
                            weight_ess,
                            fallback,
                        )
                        if args.radius_nn_readout:
                            record.update(
                                radius_nearest_neighbor_metrics(
                                    pool_radius,
                                    pool_y,
                                    training_selected,
                                    test_radius,
                                    test_cache,
                                )
                            )
                        records.append(record)
        print(
            f"Completed pool {local_pool_id + 1}/{len(pool_blocks)} "
            f"({len(pool)} candidates)",
            flush=True,
        )

    distribution = hierarchical_distribution(records)
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "dev_seeds": dev_seeds,
            "pool_seed_blocks": pool_blocks,
            "pool_id_offset": args.pool_id_offset,
            "test_seeds": test_seeds,
            "model_seed": args.model_seed,
            "traps": traps,
            "budgets": budgets,
            "strategies": strategies,
            "stochastic_repeats": args.stochastic_repeats,
            "dual_uniform_probability": args.dual_uniform_probability,
            "dual_weight_modes": dual_weight_modes,
            "dual_max_inverse_weight": args.dual_max_inverse_weight,
            "ens_candidate_limit": args.ens_candidate_limit,
            "ens_neighbors": args.ens_neighbors,
            "ens_prior": args.ens_prior,
            "rcaa_effect_neighbors": args.rcaa_effect_neighbors,
            "rcaa_effect_ridge": args.rcaa_effect_ridge,
            "icas_components": args.icas_components,
            "icas_information_ridge": args.icas_information_ridge,
            "radius_nn_readout": args.radius_nn_readout,
            "probe_type": args.probe_type,
            "device": device,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "dev_examples": len(dev_cache),
            "dev_false_claims": int(false_mask(dev_cache).sum()),
            "test_examples": len(test_cache),
        },
        "pools": pool_metadata,
        "records": records,
        "distribution": distribution,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    records_path = asset_dir / f"table_{args.run_id}_records.csv"
    distribution_path = asset_dir / f"table_{args.run_id}_distribution.csv"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(records, records_path, list(records[0]))
    write_csv(distribution, distribution_path, list(distribution[0]))
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {records_path}")
    print(f"Wrote {distribution_path}")


if __name__ == "__main__":
    main()
