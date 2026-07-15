from __future__ import annotations

import hashlib
import importlib.metadata
import itertools
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


TRAIN_LENGTH = 200
HORIZON = 40
CLAIM_THRESHOLD = 0.20
CV_ENDPOINTS = (160, 180, 200)
CV_HORIZON = 20
N54_RESERVED_START = 6000

OUTER_UNITS = (
    (
        "AttractingFixedPoint4D",
        "Lorenz1",
        "MichaelisMenten1",
        "WilsonCowanDownstream",
    ),
    (
        "Belozyorov1",
        "CoupledLogisticMapAllToAll",
        "MutualisticPop1",
        "SIS1",
    ),
    (
        "Belozyorov3",
        "CoupledMapLatticeSpatioTempChaos",
        "MooreSpiegel1",
        "PlantedTank1",
    ),
    (
        "CoupledLogisticMapTwoCycles",
        "MichaelisMenten3",
        "MooreSpiegel2",
        "PlantedTank2",
    ),
    (
        "Lorenz2",
        "Belozyorov2",
        "CoupledLogisticMapConfound",
        "WilsonCowanMultiConf",
    ),
)

SPLIT_BURNS = {
    "development": tuple(100 + 50 * index for index in range(25)),
    "pool": tuple(2000 + 50 * index for index in range(25)),
    "test": tuple(4000 + 50 * index for index in range(25)),
}

RESCOMP_GRID = tuple(
    {
        "ridge_alpha": ridge_alpha,
        "spect_rad": spect_rad,
        "sigma": sigma,
        "delta": delta,
    }
    for ridge_alpha, spect_rad, sigma, delta in itertools.product(
        (1e-4, 1e-2),
        (0.5, 0.9),
        (0.05, 0.10),
        (0.01, 0.10),
    )
)


@dataclass(frozen=True)
class ReaderChoice:
    generator: str
    reader: str
    model_seed: int
    parameters: Mapping[str, float]
    cv_rmse: float
    grid_scores: tuple[tuple[Mapping[str, float], float], ...]


@dataclass(frozen=True)
class CandidateArrays:
    key: str
    generator: str
    group_index: int
    burn_in: int
    search_features: np.ndarray
    coverage_features: np.ndarray
    false_claim: int
    z_pred: np.ndarray
    z_true: np.ndarray
    residual: np.ndarray
    factual_cv_rmse: float
    predicted_effect: float
    true_effect: float


def false_claim(
    true_effect: float,
    predicted_effect: float,
    threshold: float = CLAIM_THRESHOLD,
) -> bool:
    true_large = abs(true_effect) >= threshold
    predicted_large = abs(predicted_effect) >= threshold
    if predicted_large and not true_large:
        return True
    if predicted_large and true_large and np.sign(predicted_effect) != np.sign(
        true_effect
    ):
        return True
    return bool(
        true_large
        and abs(predicted_effect - true_effect)
        > max(threshold, 0.75 * abs(true_effect))
    )


def _validate_n53_burns() -> None:
    burns = [burn for values in SPLIT_BURNS.values() for burn in values]
    if not burns or max(burns) >= N54_RESERVED_START:
        raise RuntimeError("N53 cache construction attempted to enter the N54 reserve")


def _make_reader(
    reader: str,
    model_seed: int,
    parameters: Mapping[str, float] | None = None,
):
    import interfere

    if reader == "rescomp":
        values = dict(parameters or {})
        return interfere.ResComp(
            res_sz=50,
            map_initial="activ_f",
            rng=np.random.default_rng(int(model_seed)),
            **values,
        )
    if reader == "var":
        return interfere.VAR(
            maxlags=5,
            random_state=np.random.default_rng(int(model_seed)),
        )
    raise ValueError(f"unknown Interfere reader: {reader}")


def factual_cv_rmse(
    data: object,
    reader: str,
    model_seed: int,
    parameters: Mapping[str, float] | None = None,
) -> float:
    fold_scores: list[float] = []
    states = np.asarray(data.train_states, dtype=np.float64)
    times = np.asarray(data.train_t, dtype=np.float64)
    for endpoint in CV_ENDPOINTS:
        train_end = int(endpoint - CV_HORIZON)
        method = _make_reader(reader, model_seed, parameters)
        method.fit(
            times[:train_end],
            *data.obs_intervention.split_exog(states[:train_end]),
        )
        prediction = np.asarray(
            method.simulate(
                times[train_end - 1 : endpoint],
                prior_states=states[:train_end],
                prior_t=times[:train_end],
                intervention=data.obs_intervention,
            ),
            dtype=np.float64,
        )[1:]
        target = states[train_end:endpoint]
        scale = states[:train_end].std(axis=0) + 1e-8
        state_rmse = np.sqrt(np.mean(((prediction - target) / scale) ** 2, axis=0))
        fold_scores.append(float(np.mean(state_rmse)))
    score = float(np.mean(fold_scores))
    return score if np.isfinite(score) else float("inf")


def _generate(generator_type: type, burn_in: int):
    if int(burn_in) >= N54_RESERVED_START:
        raise RuntimeError("N53 cannot generate responses in the N54 reserve")
    generator = generator_type()
    data = generator.generate_data(
        num_train_obs=TRAIN_LENGTH,
        num_forecast_obs=HORIZON,
        num_burn_in_states=int(burn_in),
    )
    return generator, data


def select_reader_choice(
    generator_type: type,
    reader: str,
    model_seed: int,
) -> ReaderChoice:
    generator, data = _generate(generator_type, SPLIT_BURNS["development"][0])
    del generator
    settings: Sequence[Mapping[str, float]]
    settings = RESCOMP_GRID if reader == "rescomp" else ({},)
    scored: list[tuple[Mapping[str, float], float]] = []
    for parameters in settings:
        try:
            score = factual_cv_rmse(data, reader, model_seed, parameters)
        except Exception:
            score = float("inf")
        scored.append((dict(parameters), float(score)))
    best_index = min(
        range(len(scored)),
        key=lambda index: (
            scored[index][1],
            tuple(float(scored[index][0].get(name, 0.0)) for name in (
                "ridge_alpha",
                "spect_rad",
                "sigma",
                "delta",
            )),
        ),
    )
    parameters, score = scored[best_index]
    if not np.isfinite(score):
        raise RuntimeError(
            f"all factual-CV settings failed for {generator_type.__name__} seed {model_seed}"
        )
    return ReaderChoice(
        generator=generator_type.__name__,
        reader=reader,
        model_seed=int(model_seed),
        parameters=parameters,
        cv_rmse=float(score),
        grid_scores=tuple(scored),
    )


def _predict(data: object, reader: str, model_seed: int, parameters: Mapping[str, float]):
    method = _make_reader(reader, model_seed, parameters)
    train_states = np.asarray(data.train_states, dtype=np.float64)
    train_t = np.asarray(data.train_t, dtype=np.float64)
    forecast_t = np.asarray(data.forecast_t, dtype=np.float64)
    method.fit(train_t, *data.obs_intervention.split_exog(train_states))
    control = np.asarray(
        method.simulate(
            forecast_t,
            prior_states=train_states,
            prior_t=train_t,
            intervention=data.obs_intervention,
        ),
        dtype=np.float64,
    )
    method.fit(train_t, *data.do_intervention.split_exog(train_states))
    intervention = np.asarray(
        method.simulate(
            forecast_t,
            prior_states=train_states,
            prior_t=train_t,
            intervention=data.do_intervention,
        ),
        dtype=np.float64,
    )
    return control, intervention


def _declared_displacement(data: object) -> float:
    values = data.do_intervention.eval_at_times(data.forecast_t)
    if values is None:
        return 0.0
    values = np.asarray(values, dtype=np.float64)
    if values.ndim == 1:
        values = values[:, None]
    do_indices = [int(value) for value in data.do_intervention.iv_idxs]
    observational = {int(value) for value in data.obs_intervention.iv_idxs}
    train = np.asarray(data.train_states, dtype=np.float64)
    displacements: list[float] = []
    for position, target_index in enumerate(do_indices):
        if target_index in observational:
            continue
        scale = float(train[:, target_index].std()) + 1e-8
        displacements.append(
            float(np.mean(values[:, position] - train[-1, target_index]) / scale)
        )
    return float(np.mean(displacements)) if displacements else 0.0


def _dct_coefficients(values: np.ndarray, count: int = 8) -> np.ndarray:
    try:
        from scipy.fft import dct
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError("N53 feature construction requires scipy") from exc

    coefficients = dct(np.asarray(values, dtype=np.float64), type=2, norm="ortho")
    if len(coefficients) < count:
        coefficients = np.pad(coefficients, (0, count - len(coefficients)))
    return np.asarray(coefficients[:count], dtype=np.float64)


def candidate_arrays(
    generator_type: type,
    group_index: int,
    split: str,
    anchor_index: int,
    burn_in: int,
    reader_choice: ReaderChoice,
) -> CandidateArrays:
    generator, data = _generate(generator_type, burn_in)
    target_index = int(getattr(data, "target_idx", generator.target_idx))
    scale = float(np.std(data.train_states[:, target_index])) + 1e-8
    control_prediction, intervention_prediction = _predict(
        data,
        reader_choice.reader,
        reader_choice.model_seed,
        reader_choice.parameters,
    )
    z_pred = (
        intervention_prediction[:, target_index] - control_prediction[:, target_index]
    ) / scale
    z_true = (
        np.asarray(data.interv_states[:, target_index], dtype=np.float64)
        - np.asarray(data.forecast_states[:, target_index], dtype=np.float64)
    ) / scale
    cv_rmse = factual_cv_rmse(
        data,
        reader_choice.reader,
        reader_choice.model_seed,
        reader_choice.parameters,
    )
    quarter = max(1, len(z_pred) // 4)
    predicted_effect = float(np.mean(z_pred))
    true_effect = float(np.mean(z_true))
    rms = float(np.sqrt(np.mean(z_pred**2)))
    search = np.asarray(
        [
            predicted_effect,
            abs(predicted_effect),
            rms,
            float(np.max(np.abs(z_pred))),
            float(np.mean(z_pred[:quarter])),
            float(np.mean(z_pred[-quarter:])),
            float(z_pred[-1]),
            cv_rmse,
            _declared_displacement(data),
            float(np.log1p(data.train_states.shape[1])),
            float("Signal" in type(data.do_intervention).__name__),
            float(len(data.obs_intervention.iv_idxs)),
        ],
        dtype=np.float64,
    )
    normalized_trajectory = z_pred / (rms + 1e-8)
    coverage = np.concatenate([search, _dct_coefficients(normalized_trajectory)])
    finite_arrays = (
        search,
        coverage,
        z_pred,
        z_true,
        z_true - z_pred,
    )
    if not all(np.isfinite(values).all() for values in finite_arrays):
        raise RuntimeError(
            f"nonfinite N53 candidate {generator_type.__name__}/{split}/{burn_in}"
        )
    if float(np.sqrt(np.mean(z_true**2))) < CLAIM_THRESHOLD:
        raise RuntimeError(
            f"N53 candidate violates the audited nontrivial gate: "
            f"{generator_type.__name__}/{split}/{burn_in}"
        )
    return CandidateArrays(
        key=f"u{group_index}:{generator_type.__name__}:{split}:{anchor_index:02d}:{burn_in}",
        generator=generator_type.__name__,
        group_index=int(group_index),
        burn_in=int(burn_in),
        search_features=search,
        coverage_features=coverage,
        false_claim=int(false_claim(true_effect, predicted_effect)),
        z_pred=np.asarray(z_pred, dtype=np.float64),
        z_true=np.asarray(z_true, dtype=np.float64),
        residual=np.asarray(z_true - z_pred, dtype=np.float64),
        factual_cv_rmse=float(cv_rmse),
        predicted_effect=predicted_effect,
        true_effect=true_effect,
    )


def _stack_records(records: Sequence[CandidateArrays], prefix: str) -> dict[str, np.ndarray]:
    return {
        f"{prefix}_keys": np.asarray([row.key for row in records], dtype="U128"),
        f"{prefix}_generators": np.asarray(
            [row.generator for row in records], dtype="U64"
        ),
        f"{prefix}_groups": np.asarray([row.group_index for row in records], dtype=int),
        f"{prefix}_burns": np.asarray([row.burn_in for row in records], dtype=int),
        f"{prefix}_search_raw": np.stack([row.search_features for row in records]),
        f"{prefix}_coverage_raw": np.stack(
            [row.coverage_features for row in records]
        ),
        f"{prefix}_labels": np.asarray([row.false_claim for row in records], dtype=int),
        f"{prefix}_z_pred": np.stack([row.z_pred for row in records]),
        f"{prefix}_z_true": np.stack([row.z_true for row in records]),
        f"{prefix}_residual": np.stack([row.residual for row in records]),
        f"{prefix}_cv_rmse": np.asarray(
            [row.factual_cv_rmse for row in records], dtype=np.float64
        ),
        f"{prefix}_predicted_effect": np.asarray(
            [row.predicted_effect for row in records], dtype=np.float64
        ),
        f"{prefix}_true_effect": np.asarray(
            [row.true_effect for row in records], dtype=np.float64
        ),
    }


def _standardize_cache(arrays: dict[str, np.ndarray]) -> None:
    for feature_name in ("search", "coverage"):
        development = arrays[f"development_{feature_name}_raw"]
        mean = development.mean(axis=0, keepdims=True)
        scale = development.std(axis=0, keepdims=True) + 1e-8
        arrays[f"{feature_name}_mean"] = mean
        arrays[f"{feature_name}_scale"] = scale
        for split in SPLIT_BURNS:
            arrays[f"{split}_{feature_name}"] = (
                arrays[f"{split}_{feature_name}_raw"] - mean
            ) / scale


def _array_digest(arrays: Mapping[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for name in sorted(arrays):
        value = np.ascontiguousarray(arrays[name])
        digest.update(name.encode("utf-8"))
        digest.update(str(value.dtype).encode("ascii"))
        digest.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        digest.update(value.tobytes())
    return digest.hexdigest()


def prepare_unit_cache(
    outer_unit: int,
    reader: str,
    model_seed: int,
    output_path: Path,
) -> dict[str, Any]:
    _validate_n53_burns()
    if not 0 <= int(outer_unit) < len(OUTER_UNITS):
        raise ValueError("outer_unit is out of range")
    from interfere_experiments import data_generators

    generator_names = OUTER_UNITS[int(outer_unit)]
    choices = {
        name: select_reader_choice(
            getattr(data_generators, name), reader, int(model_seed)
        )
        for name in generator_names
    }
    by_split: dict[str, list[CandidateArrays]] = {
        split: [] for split in SPLIT_BURNS
    }
    for group_index, name in enumerate(generator_names):
        generator_type = getattr(data_generators, name)
        for split, burns in SPLIT_BURNS.items():
            for anchor_index, burn_in in enumerate(burns):
                by_split[split].append(
                    candidate_arrays(
                        generator_type,
                        group_index,
                        split,
                        anchor_index,
                        burn_in,
                        choices[name],
                    )
                )
    arrays: dict[str, np.ndarray] = {}
    for split, rows in by_split.items():
        arrays.update(_stack_records(rows, split))
    _standardize_cache(arrays)
    array_sha256 = _array_digest(arrays)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    with temporary.open("wb") as handle:
        np.savez_compressed(handle, **arrays)
    temporary.replace(output_path)
    manifest = {
        "schema": "n53-interfere-cache-v1",
        "outer_unit": int(outer_unit),
        "reader": reader,
        "model_seed": int(model_seed),
        "generator_names": list(generator_names),
        "split_burns": {name: list(values) for name, values in SPLIT_BURNS.items()},
        "train_length": TRAIN_LENGTH,
        "horizon": HORIZON,
        "claim_threshold": CLAIM_THRESHOLD,
        "array_sha256": array_sha256,
        "versions": {
            "interfere": importlib.metadata.version("interfere"),
            "interfere_experiments": importlib.metadata.version(
                "interfere_experiments"
            ),
            "numpy": np.__version__,
        },
        "reader_choices": {
            name: {
                "parameters": dict(choice.parameters),
                "cv_rmse": choice.cv_rmse,
                "grid_scores": [
                    {"parameters": dict(parameters), "cv_rmse": score}
                    for parameters, score in choice.grid_scores
                ],
            }
            for name, choice in choices.items()
        },
        "split_false_rates": {
            split: float(np.mean(arrays[f"{split}_labels"]))
            for split in SPLIT_BURNS
        },
        "split_counts": {
            split: int(len(arrays[f"{split}_labels"])) for split in SPLIT_BURNS
        },
    }
    manifest_path = output_path.with_suffix(".json")
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    return manifest


def load_unit_cache(path: Path) -> dict[str, np.ndarray]:
    with np.load(Path(path), allow_pickle=False) as payload:
        arrays = {name: payload[name] for name in payload.files}
    expected = _array_digest(arrays)
    manifest_path = Path(path).with_suffix(".json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["array_sha256"] != expected:
        raise RuntimeError(f"cache digest mismatch for {path}")
    return arrays
