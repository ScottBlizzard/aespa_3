from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import inspect
import json
from dataclasses import asdict, dataclass
from typing import Sequence

import numpy as np


DEFAULT_GENERATORS = (
    "AttractingFixedPoint4D",
    "Belozyorov1",
    "CoupledLogisticMapAllToAll",
    "CoupledMapLatticeSpatioTempChaos",
    "DampedOscillator1",
    "ImaginaryRoots4D",
    "KuramotoOscilator1",
    "Liping3DQuadFinance1",
    "Lorenz1",
    "LotkaVoltera1",
    "MichaelisMenten1",
    "MooreSpiegel1",
    "MutualisticPop1",
    "PlantedTank1",
    "Rossler1",
    "SIS1",
    "Thomas1",
    "WilsonCowanDownstream",
)


@dataclass(frozen=True)
class AnchorSummary:
    burn_in: int
    context_sha256: str
    finite: bool
    signed_effect: float
    trajectory_effect: float
    intervention_span: float
    predicted_effect: float | None
    effect_error: float | None
    forecast_rmse: float | None
    intervention_rmse: float | None
    false_claim: bool | None


@dataclass(frozen=True)
class GeneratorSummary:
    generator: str
    status: str
    error: str
    dimension: int
    outcome_index: int
    causal_indices: tuple[int, ...]
    observational_indices: tuple[int, ...]
    intervention_type: str
    exact_repeat: bool
    unique_contexts: int
    nontrivial_anchors: int
    anchors: tuple[AnchorSummary, ...]


def _digest(array: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(array, dtype=np.float64)
    return hashlib.sha256(contiguous.tobytes()).hexdigest()


def _as_index_tuple(values: Sequence[int] | int) -> tuple[int, ...]:
    array = np.atleast_1d(values)
    return tuple(int(value) for value in array)


def _intervention_span(intervention: object, times: np.ndarray) -> float:
    values = intervention.eval_at_times(times)
    if values is None:
        return 0.0
    values = np.asarray(values, dtype=np.float64)
    return float(np.ptp(values)) if values.size else 0.0


def _generate(generator_type: type, train_length: int, horizon: int, burn_in: int):
    generator = generator_type()
    data = generator.generate_data(
        num_train_obs=train_length,
        num_forecast_obs=horizon,
        num_burn_in_states=burn_in,
    )
    return generator, data


def _is_discrete_generator(generator: object) -> bool:
    import interfere

    model_type = generator.model_type
    if inspect.isclass(model_type):
        return issubclass(
            model_type, interfere.dynamics.base.DiscreteTimeDynamics
        )
    model = model_type(**generator.model_params)
    return isinstance(model, interfere.dynamics.base.DiscreteTimeDynamics)


def _false_claim(true_effect: float, predicted_effect: float, threshold: float) -> bool:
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
        > max(threshold, abs(true_effect) * 0.75)
    )


def _prediction_diagnostics(
    data: object,
    outcome_index: int,
    scale: float,
    true_effect: float,
    claim_threshold: float,
    forecaster: str,
    discrete_time: bool,
    maxlags: int,
    reservoir_size: int,
) -> tuple[float, float, float, float, bool]:
    import interfere
    from interfere_experiments.control_vs_resp import make_predictions

    if forecaster == "var":
        method = interfere.VAR(maxlags=maxlags)
    elif forecaster == "sindy":
        method = interfere.SINDy(
            discrete_time=discrete_time,
            max_sim_value=1_000_000,
        )
    elif forecaster == "rescomp":
        method = interfere.ResComp(
            res_sz=reservoir_size,
            map_initial="activ_f",
            rng=np.random.default_rng(0),
        )
    else:  # pragma: no cover - guarded by argparse
        raise ValueError(f"unknown forecaster: {forecaster}")
    _, forecast_prediction, intervention_prediction = make_predictions(
        method, data
    )
    predicted_delta = (
        intervention_prediction[:, outcome_index]
        - forecast_prediction[:, outcome_index]
    ) / scale
    predicted_effect = float(np.mean(predicted_delta))
    effect_error = float(abs(predicted_effect - true_effect))
    forecast_rmse = float(
        np.sqrt(
            np.mean(
                (
                    forecast_prediction[:, outcome_index]
                    - data.forecast_states[:, outcome_index]
                )
                ** 2
            )
        )
        / scale
    )
    intervention_rmse = float(
        np.sqrt(
            np.mean(
                (
                    intervention_prediction[:, outcome_index]
                    - data.interv_states[:, outcome_index]
                )
                ** 2
            )
        )
        / scale
    )
    return (
        predicted_effect,
        effect_error,
        forecast_rmse,
        intervention_rmse,
        _false_claim(true_effect, predicted_effect, claim_threshold),
    )


def audit_generator(
    generator_type: type,
    burn_ins: Sequence[int],
    train_length: int,
    horizon: int,
    nontrivial_threshold: float,
    forecaster: str,
    var_maxlags: int,
    reservoir_size: int,
) -> GeneratorSummary:
    name = generator_type.__name__
    try:
        anchors: list[AnchorSummary] = []
        first_data = None
        first_generator = None
        for burn_in in burn_ins:
            generator, data = _generate(
                generator_type, train_length, horizon, int(burn_in)
            )
            if first_data is None:
                first_data = data
                first_generator = generator

            outcome_index = getattr(
                data, "target_idx", getattr(generator, "target_idx", None)
            )
            if outcome_index is None:
                raise ValueError("generator does not declare a target_idx outcome")
            outcome_index = int(outcome_index)
            scale = float(np.std(data.train_states[:, outcome_index])) + 1e-8
            delta = (
                data.interv_states[:, outcome_index]
                - data.forecast_states[:, outcome_index]
            ) / scale
            finite = bool(
                np.isfinite(data.train_states).all()
                and np.isfinite(data.forecast_states).all()
                and np.isfinite(data.interv_states).all()
            )
            true_effect = float(np.mean(delta))
            diagnostics: tuple[float | bool | None, ...]
            if forecaster != "none":
                diagnostics = _prediction_diagnostics(
                    data,
                    outcome_index,
                    scale,
                    true_effect,
                    nontrivial_threshold,
                    forecaster,
                    _is_discrete_generator(generator),
                    var_maxlags,
                    reservoir_size,
                )
            else:
                diagnostics = (None, None, None, None, None)
            anchors.append(
                AnchorSummary(
                    burn_in=int(burn_in),
                    context_sha256=_digest(data.train_states),
                    finite=finite,
                    signed_effect=true_effect,
                    trajectory_effect=float(np.sqrt(np.mean(delta**2))),
                    intervention_span=_intervention_span(
                        data.do_intervention, data.forecast_t
                    ),
                    predicted_effect=diagnostics[0],
                    effect_error=diagnostics[1],
                    forecast_rmse=diagnostics[2],
                    intervention_rmse=diagnostics[3],
                    false_claim=diagnostics[4],
                )
            )

        assert first_data is not None and first_generator is not None
        _, repeat = _generate(
            generator_type, train_length, horizon, int(burn_ins[0])
        )
        exact_repeat = bool(
            np.array_equal(first_data.train_states, repeat.train_states)
            and np.array_equal(first_data.forecast_states, repeat.forecast_states)
            and np.array_equal(first_data.interv_states, repeat.interv_states)
        )
        observational_indices = _as_index_tuple(
            first_data.obs_intervention.iv_idxs
        )
        do_indices = _as_index_tuple(first_data.do_intervention.iv_idxs)
        causal_indices = tuple(
            index for index in do_indices if index not in observational_indices
        )
        return GeneratorSummary(
            generator=name,
            status="ok",
            error="",
            dimension=int(first_data.train_states.shape[1]),
            outcome_index=int(
                getattr(
                    first_data,
                    "target_idx",
                    getattr(first_generator, "target_idx", None),
                )
            ),
            causal_indices=causal_indices,
            observational_indices=observational_indices,
            intervention_type=type(first_data.do_intervention).__name__,
            exact_repeat=exact_repeat,
            unique_contexts=len({anchor.context_sha256 for anchor in anchors}),
            nontrivial_anchors=sum(
                anchor.finite
                and anchor.trajectory_effect >= nontrivial_threshold
                for anchor in anchors
            ),
            anchors=tuple(anchors),
        )
    except Exception as exc:
        return GeneratorSummary(
            generator=name,
            status="error",
            error=f"{type(exc).__name__}: {exc}",
            dimension=0,
            outcome_index=-1,
            causal_indices=(),
            observational_indices=(),
            intervention_type="",
            exact_repeat=False,
            unique_contexts=0,
            nontrivial_anchors=0,
            anchors=(),
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit deterministic Interfere generators for an acquisition domain."
    )
    parser.add_argument("--generators", nargs="+", default=list(DEFAULT_GENERATORS))
    parser.add_argument(
        "--burn-ins", nargs="+", type=int, default=[100, 180, 260, 340, 420]
    )
    parser.add_argument("--train-length", type=int, default=200)
    parser.add_argument("--horizon", type=int, default=40)
    parser.add_argument("--nontrivial-threshold", type=float, default=0.20)
    parser.add_argument(
        "--forecaster",
        choices=("none", "var", "sindy", "rescomp"),
        default="none",
    )
    parser.add_argument("--var-maxlags", type=int, default=5)
    parser.add_argument("--reservoir-size", type=int, default=50)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    from interfere_experiments import data_generators

    summaries = [
        audit_generator(
            getattr(data_generators, name),
            args.burn_ins,
            args.train_length,
            args.horizon,
            args.nontrivial_threshold,
            args.forecaster,
            args.var_maxlags,
            args.reservoir_size,
        )
        for name in args.generators
    ]
    payload = {
        "protocol": {
            "train_length": args.train_length,
            "horizon": args.horizon,
            "burn_ins": args.burn_ins,
            "nontrivial_threshold": args.nontrivial_threshold,
            "forecaster": args.forecaster,
            "var_maxlags": args.var_maxlags,
            "reservoir_size": args.reservoir_size,
        },
        "versions": {
            "interfere": importlib.metadata.version("interfere"),
            "interfere_experiments": importlib.metadata.version(
                "interfere_experiments"
            ),
            "numpy": np.__version__,
        },
        "summary": {
            "requested_generators": len(summaries),
            "successful_generators": sum(row.status == "ok" for row in summaries),
            "repeatable_generators": sum(row.exact_repeat for row in summaries),
            "finite_nontrivial_anchors": sum(
                row.nontrivial_anchors for row in summaries
            ),
        },
        "generators": [asdict(row) for row in summaries],
    }
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
