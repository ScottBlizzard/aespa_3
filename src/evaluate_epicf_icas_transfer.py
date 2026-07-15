from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from active_search_ens import ens_order
from correction_readouts import (
    READOUTS,
    ExtraTreesProbe,
    GatedExtraTreesProbe,
    StandardizedKNNProbe,
)
from evaluate_acst_budget import GatedRidgeProbe, representation_shift_from_feature
from evaluate_epicf_external import (
    EpiCFInstance,
    build_county_arrays,
    build_training_windows,
    fit_normalizer,
    load_epicf,
    make_instances,
    parse_ints,
    variable_names,
)
from evaluate_pooled_transformer import direct_rollout_feature, train_pooled_transformer
from evaluate_representation_probe import RidgeProbe, resolve_device
from epicf_multi_policy import (
    build_multi_county_arrays,
    build_multi_training_windows,
    fit_multi_normalizer,
    load_epicf_multi,
    make_multi_instances,
    multi_variable_names,
)
from information_constrained_search import (
    InformationConstrainedTrajectory,
    aoptimal_order,
    information_constrained_order,
    pca_information_features,
)
from metrics import evaluate_predictions
from radius_constrained_search import (
    radius_constrained_order,
    radius_support_order,
    standardize_coverage,
)
from uncertainty_coverage_herding import adaptive_uncertainty_coverage_order


STRATEGIES = (
    "random",
    "effect_claim",
    "kcenter",
    "policy_kcenter",
    "ens",
    "aoptimal",
    "radius_support",
    "icas_f150",
    "rcas_f150",
    "uncertainty_herding",
    "failure_mass_herding",
)
EPICF_MODES = ("single", "multi")
FEATURE_CONTRACTS = (
    "paired_scenario",
    "official_covariates",
    "deployment_factual",
)
POLICY_FEATURES = {
    "treatment",
    "school_treatment",
    "occupation_treatment",
}


@dataclass
class EpiCFAuditExample:
    instance: EpiCFInstance
    feature: np.ndarray
    true_delta: np.ndarray
    forecast_obs: np.ndarray
    forecast_do_direct: np.ndarray
    direct_metrics: Dict[str, float]
    search_features: np.ndarray
    information_descriptors: np.ndarray


@dataclass
class AuditTrajectory:
    order: List[int]
    streams: List[str]
    metadata: Dict[str, float] = field(default_factory=dict)


def parse_budgets(spec: str) -> List[int]:
    return [int(value.strip()) for value in spec.split(",") if value.strip()]


def parse_readouts(spec: str) -> List[str]:
    values = [value.strip() for value in spec.split(",") if value.strip()]
    unknown = sorted(set(values).difference(READOUTS))
    if unknown:
        raise ValueError(f"Unknown correction readouts: {unknown}")
    if len(values) != len(set(values)):
        raise ValueError("Correction readouts must be unique")
    return values


def feature_indices_for_contract(
    names: Sequence[str], feature_contract: str
) -> List[int]:
    if feature_contract not in FEATURE_CONTRACTS:
        raise ValueError(f"Unknown feature contract {feature_contract!r}")
    if feature_contract == "deployment_factual":
        indices = [index for index, name in enumerate(names) if not name.startswith("seir_")]
    else:
        indices = list(range(len(names)))
    if not indices or not any(names[index] in POLICY_FEATURES for index in indices):
        raise ValueError("Feature contract must retain at least one policy channel")
    return indices


def project_epicf_instance(
    instance: EpiCFInstance, feature_indices: Sequence[int]
) -> EpiCFInstance:
    indices = [int(index) for index in feature_indices]
    if len(indices) != len(set(indices)):
        raise ValueError("Feature indices must be unique")
    if any(index < 0 or index >= len(instance.variable_names) for index in indices):
        raise ValueError("Feature index is outside the EpiCF variable list")
    index_map = {old_index: new_index for new_index, old_index in enumerate(indices)}
    target = instance.intervention.target
    outcome = instance.intervention.outcome
    if target not in index_map or outcome not in index_map:
        raise ValueError("Feature contract removed the intervention target or outcome")
    return replace(
        instance,
        observed=instance.observed[:, indices].copy(),
        do_series=instance.do_series[:, indices].copy(),
        intervention=replace(
            instance.intervention,
            target=index_map[target],
            outcome=index_map[outcome],
        ),
        variable_names=[instance.variable_names[index] for index in indices],
    )


def acquisition_do_context(
    instance: EpiCFInstance, feature_contract: str
) -> np.ndarray:
    if feature_contract not in FEATURE_CONTRACTS:
        raise ValueError(f"Unknown feature contract {feature_contract!r}")
    if feature_contract == "paired_scenario":
        return instance.do_context.copy()

    factual_context = instance.context
    if feature_contract == "official_covariates":
        context = instance.do_context.copy()
        outcome = instance.intervention.outcome
        context[:, outcome] = factual_context[:, outcome]
        return context

    context = factual_context.copy()
    scenario_context = instance.do_context
    for index, name in enumerate(instance.variable_names):
        if name in POLICY_FEATURES:
            context[:, index] = scenario_context[:, index]
    return context


def split_counties_four_way(
    counties: Sequence[str],
    train_count: int,
    development_count: int,
    pool_count: int,
    test_count: int,
    seed: int,
    outer_folds: int = 1,
    partition_seed: int = 20260711,
) -> Tuple[List[str], List[str], List[str], List[str]]:
    counts = [train_count, development_count, pool_count, test_count]
    if any(count <= 0 for count in counts):
        raise ValueError("All four county splits must be nonempty")
    if sum(counts) != len(counties):
        raise ValueError(
            f"Four-way split requests {sum(counts)} counties but data contain {len(counties)}"
        )
    if outer_folds < 1 or not 0 <= seed < outer_folds:
        raise ValueError("seed must index one of the declared outer folds")
    if outer_folds == 1:
        order = list(np.random.default_rng(partition_seed).permutation(list(counties)))
        test = order[-test_count:]
        remainder = order[:-test_count]
    else:
        if outer_folds * test_count > len(counties):
            raise ValueError("Disjoint outer test folds exceed the county count")
        global_order = list(
            np.random.default_rng(partition_seed).permutation(list(counties))
        )
        test_start = seed * test_count
        test = global_order[test_start : test_start + test_count]
        test_set = set(test)
        remainder = [county for county in global_order if county not in test_set]
        remainder = list(
            np.random.default_rng(partition_seed + (seed + 1) * 1009).permutation(
                remainder
            )
        )
    order = remainder
    train_end = train_count
    development_end = train_end + development_count
    pool_end = development_end + pool_count
    return (
        sorted(order[:train_end]),
        sorted(order[train_end:development_end]),
        sorted(order[development_end:pool_end]),
        sorted(test),
    )


def cache_instances(
    model,
    instances: Sequence[EpiCFInstance],
    include_anchor_feature: bool,
    feature_contract: str = "paired_scenario",
) -> List[EpiCFAuditExample]:
    cache: List[EpiCFAuditExample] = []
    for instance in instances:
        base_feature, forecast_obs, forecast_do_direct = direct_rollout_feature(
            model,
            instance,
            instance.horizon,
            ["epicf_single_policy"],
            include_trap_features=False,
            do_context_override=acquisition_do_context(instance, feature_contract),
        )
        representation_shift = representation_shift_from_feature(
            base_feature, instance.horizon, trap_feature_dim=0
        )
        feature = base_feature
        if include_anchor_feature:
            anchor_fraction = instance.anchor_day / max(1.0, len(instance.observed) - 1)
            feature = np.concatenate(
                [feature, np.asarray([anchor_fraction], dtype=np.float32)]
            )
        true_delta = (
            instance.do_future[:, instance.intervention.outcome]
            - instance.observed_future[:, instance.intervention.outcome]
        ).astype(np.float32)
        direct_metrics = evaluate_predictions(instance, forecast_obs, forecast_do_direct)
        signed_effect = float(direct_metrics["pred_effect"])
        absolute_effect = abs(signed_effect)
        forecast_error = float(direct_metrics["forecast_error"])
        effect_error_ratio = absolute_effect / (forecast_error + 0.05)
        search_features = np.asarray(
            [absolute_effect, forecast_error, representation_shift, effect_error_ratio],
            dtype=np.float32,
        )
        information_descriptors = np.asarray(
            [
                signed_effect,
                absolute_effect,
                forecast_error,
                representation_shift,
                effect_error_ratio,
                float(instance.intervention.value),
                float(instance.intervention.target),
                float(instance.intervention.outcome),
            ],
            dtype=np.float32,
        )
        cache.append(
            EpiCFAuditExample(
                instance=instance,
                feature=np.asarray(feature, dtype=np.float32),
                true_delta=true_delta,
                forecast_obs=forecast_obs,
                forecast_do_direct=forecast_do_direct,
                direct_metrics=direct_metrics,
                search_features=search_features,
                information_descriptors=information_descriptors,
            )
        )
    return cache


def audit_matrices(
    cache: Sequence[EpiCFAuditExample],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    return (
        np.asarray([example.feature for example in cache], dtype=np.float64),
        np.asarray([example.search_features for example in cache], dtype=np.float64),
        np.asarray(
            [example.information_descriptors for example in cache], dtype=np.float64
        ),
        np.asarray(
            [example.direct_metrics["false_intervention_claim"] for example in cache],
            dtype=int,
        ),
    )


def deterministic_kcenter_order(features: np.ndarray) -> List[int]:
    features = np.asarray(features, dtype=np.float64)
    standardized = (features - features.mean(axis=0, keepdims=True)) / (
        features.std(axis=0, keepdims=True) + 1e-8
    )
    center = standardized.mean(axis=0, keepdims=True)
    selected = [int(np.argmax(np.linalg.norm(standardized - center, axis=1)))]
    remaining = np.ones(len(standardized), dtype=bool)
    remaining[selected[0]] = False
    min_distance = np.linalg.norm(standardized - standardized[selected[0]], axis=1)
    while remaining.any():
        score = min_distance.copy()
        score[~remaining] = -np.inf
        chosen = int(np.argmax(score))
        selected.append(chosen)
        remaining[chosen] = False
        min_distance = np.minimum(
            min_distance,
            np.linalg.norm(standardized - standardized[chosen], axis=1),
        )
    return selected


def policy_stratified_kcenter_order(
    features: np.ndarray, policy_groups: Sequence[str]
) -> List[int]:
    groups = sorted(set(policy_groups))
    group_orders: Dict[str, List[int]] = {}
    for group in groups:
        indices = [index for index, value in enumerate(policy_groups) if value == group]
        local = deterministic_kcenter_order(features[indices])
        group_orders[group] = [indices[index] for index in local]
    order: List[int] = []
    for offset in range(max(len(values) for values in group_orders.values())):
        for group in groups:
            if offset < len(group_orders[group]):
                order.append(group_orders[group][offset])
    return order


def information_matrices(
    development: Sequence[EpiCFAuditExample],
    pool: Sequence[EpiCFAuditExample],
    components: int,
) -> Tuple[np.ndarray, np.ndarray]:
    dev_full, _dev_search, dev_descriptors, _dev_labels = audit_matrices(development)
    pool_full, _pool_search, pool_descriptors, _pool_labels = audit_matrices(pool)
    dev_information, pool_information = pca_information_features(
        dev_full,
        pool_full,
        dev_descriptors,
        pool_descriptors,
        components,
    )
    expected_dimension = min(components, min(dev_full.shape)) + dev_descriptors.shape[1] + 1
    if dev_information.shape[1] != expected_dimension:
        raise RuntimeError("Unexpected ICAS information-basis dimension")
    return dev_information, pool_information


def radius_readout_features(
    development: Sequence[EpiCFAuditExample],
    target: Sequence[EpiCFAuditExample],
    components: int,
) -> Tuple[np.ndarray, np.ndarray]:
    dev_information, target_information = information_matrices(
        development, target, components
    )
    return standardize_coverage(
        dev_information[:, :-1], target_information[:, :-1]
    )


def locked_icas_trajectory(
    development: Sequence[EpiCFAuditExample],
    pool: Sequence[EpiCFAuditExample],
    budget: int,
    components: int,
    information_ridge: float,
    certificate_factor: float,
    ens_neighbors: int,
    ens_prior: float,
) -> InformationConstrainedTrajectory:
    _dev_full, dev_search, _dev_descriptors, dev_labels = audit_matrices(development)
    _pool_full, pool_search, _pool_descriptors, pool_labels = audit_matrices(pool)
    dev_information, pool_information = information_matrices(
        development, pool, components
    )
    return information_constrained_order(
        dev_search,
        dev_labels,
        dev_information,
        pool_search,
        pool_labels,
        pool_information,
        budget,
        certificate_factor,
        information_ridge,
        ens_neighbors,
        ens_prior,
    )


def fixed_trajectory(
    strategy: str,
    development: Sequence[EpiCFAuditExample],
    pool: Sequence[EpiCFAuditExample],
    components: int,
    information_ridge: float,
) -> AuditTrajectory:
    pool_full, pool_search, _pool_descriptors, _pool_labels = audit_matrices(pool)
    if strategy == "effect_claim":
        order = list(np.argsort(-pool_search[:, 0], kind="stable"))
    elif strategy == "kcenter":
        order = deterministic_kcenter_order(pool_full)
    elif strategy == "policy_kcenter":
        order = policy_stratified_kcenter_order(
            pool_full, [example.instance.trap for example in pool]
        )
    elif strategy == "aoptimal":
        dev_information, pool_information = information_matrices(
            development, pool, components
        )
        order, _risks = aoptimal_order(
            dev_information, pool_information, information_ridge
        )
    elif strategy == "radius_support":
        dev_information, pool_information = information_matrices(
            development, pool, components
        )
        order, _risks = radius_support_order(
            dev_information[:, :-1], pool_information[:, :-1]
        )
    else:
        raise ValueError(f"No fixed trajectory for strategy {strategy!r}")
    return AuditTrajectory([int(index) for index in order], [strategy] * len(order))


def horizon_trajectory(
    strategy: str,
    development: Sequence[EpiCFAuditExample],
    pool: Sequence[EpiCFAuditExample],
    budget: int,
    components: int,
    information_ridge: float,
    certificate_factor: float,
    ens_neighbors: int,
    ens_prior: float,
) -> AuditTrajectory:
    _dev_full, dev_search, _dev_descriptors, dev_labels = audit_matrices(development)
    _pool_full, pool_search, _pool_descriptors, pool_labels = audit_matrices(pool)
    if strategy == "ens":
        order = ens_order(
            dev_search,
            dev_labels,
            pool_search,
            pool_labels,
            budget,
            candidate_limit=0,
            neighbors=ens_neighbors,
            prior=ens_prior,
        )
        return AuditTrajectory(order, ["ens"] * len(order))
    if strategy == "icas_f150":
        result = locked_icas_trajectory(
            development,
            pool,
            budget,
            components,
            information_ridge,
            certificate_factor,
            ens_neighbors,
            ens_prior,
        )
        return AuditTrajectory(result.order, result.streams)
    if strategy == "rcas_f150":
        dev_information, pool_information = information_matrices(
            development, pool, components
        )
        result = radius_constrained_order(
            dev_search,
            dev_labels,
            dev_information[:, :-1],
            pool_search,
            pool_labels,
            pool_information[:, :-1],
            budget,
            certificate_factor=certificate_factor,
            ens_neighbors=ens_neighbors,
            ens_prior=ens_prior,
        )
        return AuditTrajectory(result.order, result.streams)
    if strategy in {"uncertainty_herding", "failure_mass_herding"}:
        dev_information, pool_information = information_matrices(
            development, pool, components
        )
        result = adaptive_uncertainty_coverage_order(
            dev_search,
            dev_labels,
            dev_information[:, :-1],
            pool_search,
            pool_labels,
            pool_information[:, :-1],
            budget,
            mode=(
                "uncertainty"
                if strategy == "uncertainty_herding"
                else "failure_mass"
            ),
            neighbors=ens_neighbors,
            prior=ens_prior,
        )
        return AuditTrajectory(
            result.order,
            [strategy] * len(result.order),
            {
                "herding_temperature": result.temperatures[-1],
                "herding_length_scale": result.length_scales[-1],
            },
        )
    raise ValueError(f"No horizon-dependent trajectory for strategy {strategy!r}")


def evaluate_repair(
    probe,
    test_cache: Sequence[EpiCFAuditExample],
    test_features: np.ndarray | None = None,
) -> Dict[str, float]:
    test_x = (
        np.asarray([example.feature for example in test_cache], dtype=np.float32)
        if test_features is None
        else np.asarray(test_features, dtype=np.float32)
    )
    if len(test_x) != len(test_cache):
        raise ValueError("test features and cache have incompatible lengths")
    predicted_delta = probe.predict(test_x)
    metrics: List[Dict[str, float]] = []
    by_policy: Dict[str, List[Dict[str, float]]] = {}
    for example, delta in zip(test_cache, predicted_delta):
        forecast_do = example.forecast_obs.copy()
        outcome = example.instance.intervention.outcome
        forecast_do[:, outcome] = example.forecast_obs[:, outcome] + delta
        row = evaluate_predictions(
            example.instance, example.forecast_obs, forecast_do
        )
        metrics.append(row)
        by_policy.setdefault(example.instance.trap, []).append(row)
    result = {
        "repair_false_claim_rate": float(
            mean(row["false_intervention_claim"] for row in metrics)
        ),
        "repair_intervention_error": float(
            mean(row["intervention_error"] for row in metrics)
        ),
        "repair_effect_error": float(mean(row["effect_error"] for row in metrics)),
    }
    result.update(
        {
            "repair_worst_policy_false_claim_rate": max(
                float(mean(row["false_intervention_claim"] for row in rows))
                for rows in by_policy.values()
            ),
            "repair_worst_policy_intervention_error": max(
                float(mean(row["intervention_error"] for row in rows))
                for rows in by_policy.values()
            ),
            "repair_worst_policy_effect_error": max(
                float(mean(row["effect_error"] for row in rows))
                for rows in by_policy.values()
            ),
        }
    )
    return result


def summarize_direct(cache: Sequence[EpiCFAuditExample]) -> Dict[str, float]:
    by_policy: Dict[str, List[EpiCFAuditExample]] = {}
    for example in cache:
        by_policy.setdefault(example.instance.trap, []).append(example)
    result = {
        "forecast_error": float(
            mean(example.direct_metrics["forecast_error"] for example in cache)
        ),
        "intervention_error": float(
            mean(example.direct_metrics["intervention_error"] for example in cache)
        ),
        "effect_error": float(
            mean(example.direct_metrics["effect_error"] for example in cache)
        ),
        "false_claim_rate": float(
            mean(
                example.direct_metrics["false_intervention_claim"]
                for example in cache
            )
        ),
    }
    result.update(
        {
            "worst_policy_intervention_error": max(
                float(
                    mean(
                        example.direct_metrics["intervention_error"]
                        for example in rows
                    )
                )
                for rows in by_policy.values()
            ),
            "worst_policy_false_claim_rate": max(
                float(
                    mean(
                        example.direct_metrics["false_intervention_claim"]
                        for example in rows
                    )
                )
                for rows in by_policy.values()
            ),
        }
    )
    return result


def make_record(
    strategy: str,
    budget: int,
    repeat: int,
    learner: str,
    selected: Sequence[int],
    streams: Sequence[str],
    pool: Sequence[EpiCFAuditExample],
    repair_metrics: Dict[str, float],
    split_seed: int,
    model_seed: int,
    trajectory_metadata: Dict[str, float] | None = None,
) -> Dict[str, object]:
    labels = [
        int(pool[index].direct_metrics["false_intervention_claim"])
        for index in selected
    ]
    keys = [
        f"{pool[index].instance.county}:{pool[index].instance.anchor_day}:"
        f"{pool[index].instance.trap}"
        for index in selected
    ]
    trajectory_metadata = trajectory_metadata or {}
    return {
        "split_seed": split_seed,
        "model_seed": model_seed,
        "strategy": strategy,
        "budget": budget,
        "repeat": repeat,
        "learner": learner,
        "discoveries": int(sum(labels)),
        "discovery_rate": float(mean(labels)),
        "pool_false_claims": int(
            sum(
                int(example.direct_metrics["false_intervention_claim"])
                for example in pool
            )
        ),
        "pool_size": len(pool),
        "selected_counties": len(
            {pool[index].instance.county for index in selected}
        ),
        "certificate_queries": int(
            sum(stream == "certificate" for stream in streams[: len(selected)])
        ),
        "certificate_fallbacks": int(
            sum(
                stream == "certificate_fallback"
                for stream in streams[: len(selected)]
            )
        ),
        "selected_labels": "".join(str(label) for label in labels),
        "selected_keys": ";".join(keys),
        "herding_temperature": trajectory_metadata.get("herding_temperature"),
        "herding_length_scale": trajectory_metadata.get("herding_length_scale"),
        **repair_metrics,
    }


def aggregate_records(records: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    grouped: Dict[Tuple[object, ...], List[Dict[str, object]]] = {}
    keys = ("strategy", "budget", "learner")
    for record in records:
        grouped.setdefault(tuple(record[key] for key in keys), []).append(record)
    out: List[Dict[str, object]] = []
    for group, rows in sorted(grouped.items()):
        item: Dict[str, object] = dict(zip(keys, group))
        item["repeats"] = len(rows)
        for metric in (
            "discoveries",
            "repair_false_claim_rate",
            "repair_intervention_error",
            "repair_effect_error",
            "repair_worst_policy_false_claim_rate",
            "repair_worst_policy_intervention_error",
            "repair_worst_policy_effect_error",
            "certificate_fallbacks",
        ):
            item[metric] = float(mean(float(row[metric]) for row in rows))
        out.append(item)
    return out


def write_csv(rows: Sequence[Dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# N43 EpiCF ICAS Transfer",
        "",
        f"Run: `{payload['run_id']}`",
        f"Split/model seed: `{payload['config']['split_seed']}` / `{payload['config']['model_seed']}`",
        "",
        "## Direct Held-Out Readout",
        "",
        "```text",
        json.dumps(payload["direct_test"], indent=2),
        "```",
        "",
        "## Acquisition and Repair",
        "",
        "| Strategy | B | Learner | Discovery | False claim | Scenario RMSE | Effect error | Fallbacks |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in payload["aggregate"]:
        lines.append(
            "| {strategy} | {budget} | {learner} | {discoveries:.3f} | "
            "{repair_false_claim_rate:.4f} | {repair_intervention_error:.4f} | "
            "{repair_effect_error:.4f} | {certificate_fallbacks:.2f} |".format(
                **row
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="epicf_icas_transfer_local")
    parser.add_argument("--data-path", default="../external/epicf/single_policy_data.csv")
    parser.add_argument("--epicf-mode", choices=EPICF_MODES, default="single")
    parser.add_argument(
        "--feature-contract", choices=FEATURE_CONTRACTS, default="paired_scenario"
    )
    parser.add_argument("--anchors", default="42,55,62,69,76,90,104,118,132")
    parser.add_argument("--budgets", default="5,10,20,40")
    parser.add_argument("--strategies", default=",".join(STRATEGIES))
    parser.add_argument("--train-counties", type=int, default=80)
    parser.add_argument("--development-counties", type=int, default=25)
    parser.add_argument("--pool-counties", type=int, default=24)
    parser.add_argument("--test-counties", type=int, default=24)
    parser.add_argument("--split-seed", type=int, default=0)
    parser.add_argument("--outer-folds", type=int, default=5)
    parser.add_argument("--partition-seed", type=int, default=20260711)
    parser.add_argument("--model-seed", type=int, default=0)
    parser.add_argument("--random-repeats", type=int, default=10)
    parser.add_argument("--horizon", type=int, default=21)
    parser.add_argument("--lag", type=int, default=21)
    parser.add_argument("--d-model", type=int, default=96)
    parser.add_argument("--nhead", type=int, default=4)
    parser.add_argument("--layers", type=int, default=3)
    parser.add_argument("--ff-mult", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=45)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--ridge-probe-ridge", type=float, default=1.0)
    parser.add_argument("--gated-probe-ridge", type=float, default=10.0)
    parser.add_argument("--readouts", default="ridge,gated_ridge")
    parser.add_argument("--knn-neighbors", type=int, default=5)
    parser.add_argument("--extra-trees-estimators", type=int, default=128)
    parser.add_argument("--extra-trees-min-samples-leaf", type=int, default=2)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--icas-components", type=int, default=12)
    parser.add_argument("--icas-information-ridge", type=float, default=10.0)
    parser.add_argument("--icas-certificate-factor", type=float, default=1.5)
    parser.add_argument("--ens-neighbors", type=int, default=25)
    parser.add_argument("--ens-prior", type=float, default=1.0)
    parser.add_argument("--include-anchor-feature", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    budgets = sorted(parse_budgets(args.budgets))
    readouts = parse_readouts(args.readouts)
    strategies = [value.strip() for value in args.strategies.split(",") if value.strip()]
    unknown = sorted(set(strategies).difference(STRATEGIES))
    if unknown:
        raise ValueError(f"Unknown strategies: {unknown}")
    policy_scenarios = 1 if args.epicf_mode == "single" else 3
    if max(budgets) > args.pool_counties * len(parse_ints(args.anchors)) * policy_scenarios:
        raise ValueError("Largest budget exceeds active-pool candidate count")

    frame = (
        load_epicf(Path(args.data_path))
        if args.epicf_mode == "single"
        else load_epicf_multi(Path(args.data_path))
    )
    counties = sorted(frame["county"].unique())
    train_counties, development_counties, pool_counties, test_counties = (
        split_counties_four_way(
            counties,
            args.train_counties,
            args.development_counties,
            args.pool_counties,
            args.test_counties,
            args.split_seed,
            args.outer_folds,
            args.partition_seed,
        )
    )
    if args.epicf_mode == "single":
        normalizer_mean, normalizer_std = fit_normalizer(frame, train_counties)
        builder = build_county_arrays
        window_builder = build_training_windows
        instance_builder = make_instances
        all_variable_names = variable_names()
    else:
        normalizer_mean, normalizer_std = fit_multi_normalizer(
            frame, train_counties
        )
        builder = build_multi_county_arrays
        window_builder = build_multi_training_windows
        instance_builder = make_multi_instances
        all_variable_names = multi_variable_names()
    feature_indices = feature_indices_for_contract(
        all_variable_names, args.feature_contract
    )
    model_variable_names = [all_variable_names[index] for index in feature_indices]
    train_arrays = builder(frame, train_counties, normalizer_mean, normalizer_std)
    development_arrays = builder(
        frame, development_counties, normalizer_mean, normalizer_std
    )
    pool_arrays = builder(frame, pool_counties, normalizer_mean, normalizer_std)
    test_arrays = builder(frame, test_counties, normalizer_mean, normalizer_std)
    x_train, y_train = window_builder(train_arrays, args.lag)
    x_train = x_train[:, :, feature_indices]
    y_train = y_train[:, feature_indices]
    device = resolve_device(args.device)
    model, train_losses = train_pooled_transformer(
        x=x_train,
        y=y_train,
        dim=y_train.shape[1],
        lag=args.lag,
        d_model=args.d_model,
        nhead=args.nhead,
        layers=args.layers,
        ff_mult=args.ff_mult,
        dropout=args.dropout,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        seed=args.model_seed,
        device=device,
    )

    anchors = parse_ints(args.anchors)
    development = cache_instances(
        model,
        [
            project_epicf_instance(instance, feature_indices)
            for instance in instance_builder(development_arrays, anchors, args.horizon)
        ],
        args.include_anchor_feature,
        args.feature_contract,
    )
    pool = cache_instances(
        model,
        [
            project_epicf_instance(instance, feature_indices)
            for instance in instance_builder(pool_arrays, anchors, args.horizon)
        ],
        args.include_anchor_feature,
        args.feature_contract,
    )
    test_cache = cache_instances(
        model,
        [
            project_epicf_instance(instance, feature_indices)
            for instance in instance_builder(test_arrays, anchors, args.horizon)
        ],
        args.include_anchor_feature,
        args.feature_contract,
    )
    pool_x = np.asarray([example.feature for example in pool], dtype=np.float32)
    pool_y = np.asarray([example.true_delta for example in pool], dtype=np.float32)
    pool_radius_x: np.ndarray | None = None
    test_radius_x: np.ndarray | None = None
    if "radius_1nn" in readouts:
        _dev_radius, pool_radius_x = radius_readout_features(
            development, pool, args.icas_components
        )
        _dev_radius, test_radius_x = radius_readout_features(
            development, test_cache, args.icas_components
        )
    records: List[Dict[str, object]] = []

    fixed: Dict[str, AuditTrajectory] = {}
    for strategy in strategies:
        if strategy in {
            "effect_claim",
            "kcenter",
            "policy_kcenter",
            "aoptimal",
            "radius_support",
        }:
            fixed[strategy] = fixed_trajectory(
                strategy,
                development,
                pool,
                args.icas_components,
                args.icas_information_ridge,
            )

    for strategy_index, strategy in enumerate(strategies):
        repeats = args.random_repeats if strategy == "random" else 1
        for repeat in range(repeats):
            if strategy == "random":
                rng = np.random.default_rng(
                    args.split_seed * 1_000_003
                    + args.model_seed * 100_003
                    + strategy_index * 7_919
                    + repeat * 1_009
                )
                order = [int(index) for index in rng.permutation(len(pool))]
                common_trajectory = AuditTrajectory(order, ["random"] * len(order))
            elif strategy in fixed:
                common_trajectory = fixed[strategy]
            else:
                common_trajectory = None

            for budget in budgets:
                trajectory = (
                    common_trajectory
                    if common_trajectory is not None
                    else horizon_trajectory(
                        strategy,
                        development,
                        pool,
                        budget,
                        args.icas_components,
                        args.icas_information_ridge,
                        args.icas_certificate_factor,
                        args.ens_neighbors,
                        args.ens_prior,
                    )
                )
                if trajectory is None:
                    raise RuntimeError("Missing acquisition trajectory")
                selected = trajectory.order[:budget]
                streams = trajectory.streams[:budget]
                if len(selected) != budget or len(set(selected)) != budget:
                    raise RuntimeError(f"{strategy} returned an invalid budget prefix")

                for learner_name in readouts:
                    learner_pool_x = pool_x
                    learner_test_x = None
                    if learner_name == "ridge":
                        probe = RidgeProbe(ridge=args.ridge_probe_ridge)
                    elif learner_name == "gated_ridge":
                        probe = GatedRidgeProbe(
                            ridge=args.gated_probe_ridge,
                            effect_threshold=args.effect_threshold,
                            gate_threshold=args.gate_threshold,
                            gate_mode="soft",
                        )
                    elif learner_name == "radius_1nn":
                        if pool_radius_x is None or test_radius_x is None:
                            raise RuntimeError("Missing radius readout features")
                        learner_pool_x = pool_radius_x
                        learner_test_x = test_radius_x
                        probe = StandardizedKNNProbe(neighbors=1, standardize=False)
                    elif learner_name == "standardized_5nn":
                        probe = StandardizedKNNProbe(
                            neighbors=args.knn_neighbors, standardize=True
                        )
                    elif learner_name == "extra_trees":
                        probe = ExtraTreesProbe(
                            estimators=args.extra_trees_estimators,
                            min_samples_leaf=args.extra_trees_min_samples_leaf,
                            random_state=0,
                        )
                    elif learner_name == "gated_extra_trees":
                        probe = GatedExtraTreesProbe(
                            estimators=args.extra_trees_estimators,
                            min_samples_leaf=args.extra_trees_min_samples_leaf,
                            random_state=0,
                            effect_threshold=args.effect_threshold,
                        )
                    else:  # pragma: no cover - parse_readouts guards this branch
                        raise ValueError(f"Unsupported correction readout {learner_name}")
                    probe.fit(learner_pool_x[selected], pool_y[selected])
                    repair_metrics = evaluate_repair(
                        probe, test_cache, learner_test_x
                    )
                    records.append(
                        make_record(
                            strategy,
                            budget,
                            repeat,
                            learner_name,
                            selected,
                            streams,
                            pool,
                            repair_metrics,
                            args.split_seed,
                            args.model_seed,
                            trajectory.metadata,
                        )
                    )

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "epicf_mode": args.epicf_mode,
            "feature_contract": args.feature_contract,
            "model_variable_names": model_variable_names,
            "split_seed": args.split_seed,
            "outer_folds": args.outer_folds,
            "partition_seed": args.partition_seed,
            "model_seed": args.model_seed,
            "train_counties": train_counties,
            "development_counties": development_counties,
            "pool_counties": pool_counties,
            "test_counties": test_counties,
            "anchors": anchors,
            "budgets": budgets,
            "strategies": strategies,
            "random_repeats": args.random_repeats,
            "horizon": args.horizon,
            "lag": args.lag,
            "d_model": args.d_model,
            "nhead": args.nhead,
            "layers": args.layers,
            "ff_mult": args.ff_mult,
            "dropout": args.dropout,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "weight_decay": args.weight_decay,
            "icas_components": args.icas_components,
            "icas_information_ridge": args.icas_information_ridge,
            "icas_certificate_factor": args.icas_certificate_factor,
            "ens_neighbors": args.ens_neighbors,
            "ens_prior": args.ens_prior,
            "ridge_probe_ridge": args.ridge_probe_ridge,
            "gated_probe_ridge": args.gated_probe_ridge,
            "readouts": readouts,
            "knn_neighbors": args.knn_neighbors,
            "extra_trees_estimators": args.extra_trees_estimators,
            "extra_trees_min_samples_leaf": args.extra_trees_min_samples_leaf,
            "gate_threshold": args.gate_threshold,
            "effect_threshold": args.effect_threshold,
            "include_anchor_feature": args.include_anchor_feature,
            "acquisition_context_rule": {
                "paired_scenario": "scenario outcome, policy, and state prefix",
                "official_covariates": "factual outcome plus scenario policy and state prefix",
                "deployment_factual": "factual outcome and covariates plus scenario policy prefix",
            }[args.feature_contract],
            "counterfactual_future_usage": "post-query label only",
            "device": device,
        },
        "training": {
            "n_windows": len(x_train),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "development_candidates": len(development),
            "development_false_claims": int(audit_matrices(development)[3].sum()),
            "pool_candidates": len(pool),
            "pool_false_claims": int(audit_matrices(pool)[3].sum()),
            "test_candidates": len(test_cache),
        },
        "direct_test": summarize_direct(test_cache),
        "records": records,
        "aggregate": aggregate_records(records),
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    markdown_path = out_dir / f"{args.run_id}.md"
    records_path = asset_dir / f"table_{args.run_id}_records.csv"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, markdown_path)
    write_csv(records, records_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {markdown_path}")
    print(f"Wrote {records_path}")


if __name__ == "__main__":
    main()
