from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from active_search_ens import knn_probability_state  # noqa: E402


BUDGETS = (20, 40, 60, 80)


def leave_one_out_knn_probability(
    features: np.ndarray,
    labels: np.ndarray,
    *,
    neighbors: int = 25,
    prior: float = 1.0,
) -> np.ndarray:
    matrix = np.asarray(features, dtype=np.float64)
    outcomes = np.asarray(labels, dtype=int)
    if matrix.ndim != 2 or outcomes.shape != (len(matrix),):
        raise ValueError("features and labels must be aligned")
    if not 1 <= int(neighbors) < len(matrix):
        raise ValueError("neighbors must be between one and n-1")
    if prior <= 0:
        raise ValueError("prior must be positive")
    distances = np.linalg.norm(matrix[:, None, :] - matrix[None, :, :], axis=2)
    np.fill_diagonal(distances, np.inf)
    nearest = np.argpartition(distances, int(neighbors) - 1, axis=1)[:, :neighbors]
    positives = outcomes[nearest].sum(axis=1).astype(np.float64)
    return (positives + float(prior)) / (int(neighbors) + 2.0 * float(prior))


def group_tail_score(values: np.ndarray, groups: np.ndarray) -> np.ndarray:
    prediction = np.asarray(values, dtype=np.float64)
    group_values = np.asarray(groups)
    if prediction.shape != (len(group_values),) or not np.all(np.isfinite(prediction)):
        raise ValueError("values and groups must be finite and aligned")
    scores = np.empty(len(prediction), dtype=np.float64)
    for group in np.unique(group_values):
        indices = np.flatnonzero(group_values == group)
        order = indices[np.argsort(prediction[indices], kind="stable")]
        ranks = np.empty(len(indices), dtype=np.float64)
        sorted_values = prediction[order]
        start = 0
        while start < len(order):
            end = start + 1
            while end < len(order) and sorted_values[end] == sorted_values[start]:
                end += 1
            average_rank = 0.5 * (start + end - 1)
            ranks[start:end] = average_rank
            start = end
        percentiles = ranks / max(1, len(order) - 1)
        scores[order] = np.abs(2.0 * percentiles - 1.0)
    return scores


def choose_guard_expert(context_ap: float, tail_ap: float) -> str:
    return "tail" if float(tail_ap) > float(context_ap) + 1e-12 else "context"


def quota_top_indices(
    scores: np.ndarray,
    groups: np.ndarray,
    group_counts: Mapping[Any, int],
) -> tuple[int, ...]:
    score_values = np.asarray(scores, dtype=np.float64)
    group_values = np.asarray(groups)
    if score_values.shape != (len(group_values),):
        raise ValueError("scores and groups must be aligned")
    selected: list[int] = []
    for group, count in group_counts.items():
        candidates = np.flatnonzero(group_values == group)
        if not 0 <= int(count) <= len(candidates):
            raise ValueError("group quota exceeds available candidates")
        order = candidates[np.argsort(-score_values[candidates], kind="stable")]
        selected.extend(int(index) for index in order[: int(count)])
    if len(selected) != sum(int(value) for value in group_counts.values()):
        raise RuntimeError("quota selection has the wrong size")
    return tuple(sorted(selected))


def _metrics(labels: np.ndarray, scores: np.ndarray) -> tuple[float, float | None]:
    from sklearn.metrics import average_precision_score, roc_auc_score

    outcomes = np.asarray(labels, dtype=int)
    values = np.asarray(scores, dtype=np.float64)
    if len(np.unique(outcomes)) < 2:
        # Ranking is unidentifiable when every candidate has the same outcome.
        # AP reduces to prevalence; AUROC has no defined positive-negative pair.
        return float(outcomes.mean()), None
    return float(average_precision_score(outcomes, values)), float(
        roc_auc_score(outcomes, values)
    )


def _n58_static(path: Path) -> dict[int, tuple[int, ...]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        int(row["budget"]): tuple(int(index) for index in row["selected_indices"])
        for row in payload["selections"]
        if row["strategy"] == "static_affine_d"
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _unit_weighted_gain(
    budget_rows: Sequence[Mapping[str, Any]], reader: str, budget: int
) -> float:
    relevant = [
        row
        for row in budget_rows
        if row["reader"] == reader and int(row["budget"]) == int(budget)
    ]
    by_unit: defaultdict[int, list[float]] = defaultdict(list)
    for row in relevant:
        by_unit[int(row["outer_unit"])].append(
            float(row["selected_minus_static_discoveries"])
        )
    if set(by_unit) != set(range(5)):
        raise RuntimeError("N60A is missing an outer unit")
    return float(np.mean([np.mean(values) for values in by_unit.values()]))


def _markdown(
    decision: Mapping[str, Any],
    cell_rows: Sequence[Mapping[str, Any]],
    budget_rows: Sequence[Mapping[str, Any]],
) -> str:
    choices = Counter(str(row["selected_expert"]) for row in cell_rows)
    lines = [
        "# N60A Development-Selected Failure Experts",
        "",
        "Status: viewed-N53 score diagnosis only; no fresh data authorized.",
        "",
        f"Expert choices: context={choices['context']}, tail={choices['tail']}.",
        "",
        "| Reader | B | Selected-static discovery | Pass |",
        "|---|---:|---:|---|",
    ]
    for reader in ("rescomp", "var"):
        for budget in BUDGETS:
            value = decision["reader_gates"][reader]["gains"][str(budget)]
            lines.append(f"| {reader} | {budget} | {value:+.3f} | {value >= 0.0} |")
    lines.extend(
        [
            "",
            f"Decision: `{decision['recommendation']}`",
            "",
            "This diagnostic cannot rescue N59B or open N54.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--n58-run", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sources = {
        "rescomp": sorted((args.rescomp_run / "cache").glob("n53_u*_rescomp_s*.npz")),
        "var": sorted((args.var_run / "cache").glob("n53_u*_var_s*.npz")),
    }
    if len(sources["rescomp"]) != 14 or len(sources["var"]) != 5:
        raise RuntimeError("expected the immutable 14/5 N53 cache matrix")
    cell_rows: list[dict[str, Any]] = []
    budget_rows: list[dict[str, Any]] = []
    manifest = []
    for reader, paths in sources.items():
        for cache in paths:
            with np.load(cache, allow_pickle=False) as loaded:
                arrays = {name: loaded[name] for name in loaded.files}
            key_parts = cache.stem.split("_")
            outer_unit = int(key_parts[1].removeprefix("u"))
            model_seed = int(key_parts[3].removeprefix("s"))
            context_development = leave_one_out_knn_probability(
                arrays["development_search"],
                arrays["development_labels"],
                neighbors=25,
                prior=1.0,
            )
            context_pool = knn_probability_state(
                arrays["development_search"],
                arrays["development_labels"],
                arrays["pool_search"],
                25,
                1.0,
            )[0]
            tail_development = group_tail_score(
                arrays["development_predicted_effect"],
                arrays["development_generators"],
            )
            tail_pool = group_tail_score(
                arrays["pool_predicted_effect"], arrays["pool_generators"]
            )
            context_dev_ap, context_dev_auc = _metrics(
                arrays["development_labels"], context_development
            )
            tail_dev_ap, tail_dev_auc = _metrics(
                arrays["development_labels"], tail_development
            )
            selected_expert = choose_guard_expert(context_dev_ap, tail_dev_ap)
            selected_pool = tail_pool if selected_expert == "tail" else context_pool
            context_pool_ap, context_pool_auc = _metrics(
                arrays["pool_labels"], context_pool
            )
            tail_pool_ap, tail_pool_auc = _metrics(arrays["pool_labels"], tail_pool)
            selected_pool_ap, selected_pool_auc = _metrics(
                arrays["pool_labels"], selected_pool
            )
            cell_rows.append(
                {
                    "reader": reader,
                    "outer_unit": outer_unit,
                    "model_seed": model_seed,
                    "selected_expert": selected_expert,
                    "development_ranking_identifiable": context_dev_auc is not None,
                    "pool_ranking_identifiable": context_pool_auc is not None,
                    "development_context_ap": context_dev_ap,
                    "development_tail_ap": tail_dev_ap,
                    "development_context_auc": context_dev_auc,
                    "development_tail_auc": tail_dev_auc,
                    "pool_context_ap": context_pool_ap,
                    "pool_tail_ap": tail_pool_ap,
                    "pool_selected_ap": selected_pool_ap,
                    "pool_context_auc": context_pool_auc,
                    "pool_tail_auc": tail_pool_auc,
                    "pool_selected_auc": selected_pool_auc,
                }
            )
            n58_path = (
                args.n58_run
                / "results"
                / f"n58_u{outer_unit}_{reader}_s{model_seed}.json"
            )
            static = _n58_static(n58_path)
            for budget in BUDGETS:
                static_indices = static[budget]
                group_counts = Counter(
                    arrays["pool_generators"][list(static_indices)].tolist()
                )
                context_indices = quota_top_indices(
                    context_pool, arrays["pool_generators"], group_counts
                )
                tail_indices = quota_top_indices(
                    tail_pool, arrays["pool_generators"], group_counts
                )
                selected_indices = (
                    tail_indices if selected_expert == "tail" else context_indices
                )
                labels = np.asarray(arrays["pool_labels"], dtype=int)
                static_discoveries = int(labels[list(static_indices)].sum())
                context_discoveries = int(labels[list(context_indices)].sum())
                tail_discoveries = int(labels[list(tail_indices)].sum())
                selected_discoveries = int(labels[list(selected_indices)].sum())
                budget_rows.append(
                    {
                        "reader": reader,
                        "outer_unit": outer_unit,
                        "model_seed": model_seed,
                        "budget": budget,
                        "selected_expert": selected_expert,
                        "static_discoveries": static_discoveries,
                        "context_discoveries": context_discoveries,
                        "tail_discoveries": tail_discoveries,
                        "selected_discoveries": selected_discoveries,
                        "selected_minus_static_discoveries": (
                            selected_discoveries - static_discoveries
                        ),
                        "selected_minus_context_discoveries": (
                            selected_discoveries - context_discoveries
                        ),
                    }
                )
            manifest.append(
                {
                    "file": cache.name,
                    "bytes": cache.stat().st_size,
                    "sha256": _sha256(cache),
                }
            )

    reader_gates = {}
    for reader in ("rescomp", "var"):
        gains = {
            str(budget): _unit_weighted_gain(budget_rows, reader, budget)
            for budget in BUDGETS
        }
        reader_gates[reader] = {
            "gains": gains,
            "nonnegative_every_budget": all(value >= 0.0 for value in gains.values()),
            "strictly_positive_at_least_once": any(
                value > 0.0 for value in gains.values()
            ),
        }
        reader_gates[reader]["pass"] = bool(
            reader_gates[reader]["nonnegative_every_budget"]
            and reader_gates[reader]["strictly_positive_at_least_once"]
        )
    passed = all(gate["pass"] for gate in reader_gates.values())
    decision = {
        "schema": "n60a-failure-expert-decision-v1",
        "status": "VIEWED_N53_DIAGNOSTIC_ONLY",
        "reader_gates": reader_gates,
        "pass": passed,
        "recommendation": "FREEZE_N60B" if passed else "STOP_DIWS_METHOD_DEVELOPMENT",
        "fresh_data_authorized": False,
        "old_n54_reserve_authorized": False,
        "expert_choice_counts": dict(
            Counter(str(row["selected_expert"]) for row in cell_rows)
        ),
        "input_manifest": manifest,
    }
    prefix = args.output_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    _write_csv(prefix.with_name(prefix.name + "_cells.csv"), cell_rows)
    _write_csv(prefix.with_name(prefix.name + "_budgets.csv"), budget_rows)
    prefix.with_suffix(".json").write_text(
        json.dumps(decision, indent=2, sort_keys=True), encoding="utf-8"
    )
    prefix.with_suffix(".md").write_text(
        _markdown(decision, cell_rows, budget_rows), encoding="utf-8"
    )
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    main()
