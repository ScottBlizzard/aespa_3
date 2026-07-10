from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_fig1 import make_scatter, parse_seeds, summarize, write_markdown
from evaluate_representation_probe import RidgeProbe, last_window, make_lagged_windows, resolve_device
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from forecasters import OracleSCMForecaster, RidgeVARForecaster
from metrics import evaluate_predictions


NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


def parse_traps(spec: str) -> List[str]:
    return [x.strip() for x in spec.split(",") if x.strip()]


def import_torch():
    try:
        import torch
        from torch import nn
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "evaluate_pooled_transformer.py requires PyTorch. "
            "Install torch in the experiment environment first."
        ) from exc
    return torch, nn


def build_observational_training_set(
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    lag: int,
    intervention_scale: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, train_length, horizon, noise_scale, intervention_scale)
            x, y = make_lagged_windows(instance.context, lag)
            xs.append(x)
            ys.append(y)
    return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0)


def make_transformer_class():
    torch, nn = import_torch()

    class WindowTransformer(nn.Module):
        def __init__(
            self,
            dim: int,
            lag: int,
            d_model: int,
            nhead: int,
            layers: int,
            ff_mult: int,
            dropout: float,
        ):
            super().__init__()
            self.input_proj = nn.Linear(dim, d_model)
            self.pos = nn.Parameter(torch.zeros(1, lag, d_model))
            encoder_layer = nn.TransformerEncoderLayer(
                d_model=d_model,
                nhead=nhead,
                dim_feedforward=d_model * ff_mult,
                dropout=dropout,
                activation="gelu",
                batch_first=True,
                norm_first=True,
            )
            self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=layers)
            self.norm = nn.LayerNorm(d_model)
            self.head = nn.Linear(d_model, dim)

        def encode(self, x):
            z = self.input_proj(x) + self.pos[:, : x.shape[1], :]
            z = self.encoder(z)
            return self.norm(z[:, -1, :])

        def forward(self, x):
            return self.head(self.encode(x))

    return torch, WindowTransformer


class PooledTransformerAdapter:
    name = "pooled_transformer_direct"

    def __init__(self, model, lag: int, device: str):
        self.model = model
        self.lag = lag
        self.device = device
        self.torch, _ = import_torch()

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        self.model.eval()
        history = np.asarray(context, dtype=np.float32).copy()
        preds = []
        with self.torch.no_grad():
            for _ in range(horizon):
                window = last_window(history, self.lag).astype(np.float32)
                x = self.torch.as_tensor(window[None, :, :], device=self.device)
                pred = self.model(x).detach().cpu().numpy()[0]
                preds.append(pred)
                history = np.vstack([history, pred])
        return np.asarray(preds)

    def encode(self, context: np.ndarray) -> np.ndarray:
        self.model.eval()
        window = last_window(np.asarray(context, dtype=np.float32), self.lag).astype(np.float32)
        with self.torch.no_grad():
            x = self.torch.as_tensor(window[None, :, :], device=self.device)
            return self.model.encode(x).detach().cpu().numpy()[0]


def train_pooled_transformer(
    x: np.ndarray,
    y: np.ndarray,
    dim: int,
    lag: int,
    d_model: int,
    nhead: int,
    layers: int,
    ff_mult: int,
    dropout: float,
    epochs: int,
    batch_size: int,
    lr: float,
    weight_decay: float,
    seed: int,
    device: str,
) -> Tuple[PooledTransformerAdapter, List[float]]:
    torch, WindowTransformer = make_transformer_class()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = WindowTransformer(
        dim=dim,
        lag=lag,
        d_model=d_model,
        nhead=nhead,
        layers=layers,
        ff_mult=ff_mult,
        dropout=dropout,
    ).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    losses = []

    for _epoch in range(epochs):
        model.train()
        order = rng.permutation(len(x))
        epoch_losses = []
        for start in range(0, len(order), batch_size):
            idx = order[start : start + batch_size]
            xb = torch.as_tensor(x[idx], dtype=torch.float32, device=device)
            yb = torch.as_tensor(y[idx], dtype=torch.float32, device=device)
            pred = model(xb)
            loss = torch.mean((pred - yb) ** 2)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            epoch_losses.append(float(loss.detach().cpu()))
        losses.append(float(mean(epoch_losses)))

    for param in model.parameters():
        param.requires_grad_(False)
    model.eval()
    return PooledTransformerAdapter(model=model, lag=lag, device=device), losses


def direct_rollout_feature(
    model: PooledTransformerAdapter,
    instance: TrapInstance,
    horizon: int,
    traps: Sequence[str],
    include_trap_features: bool,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    z_obs = model.encode(instance.context)
    z_do = model.encode(instance.do_context)
    forecast_obs = model.forecast(instance.context, horizon)
    forecast_do = model.forecast(instance.do_context, horizon)
    outcome = instance.intervention.outcome
    direct_delta = forecast_do[:, outcome] - forecast_obs[:, outcome]
    meta = np.asarray(
        [
            instance.intervention.value,
            float(instance.intervention.target),
            float(instance.intervention.outcome),
        ],
        dtype=np.float32,
    )
    pieces = [z_obs, z_do, z_do - z_obs, direct_delta.astype(np.float32), meta]
    if include_trap_features:
        one_hot = np.asarray([float(instance.trap == trap) for trap in traps], dtype=np.float32)
        pieces.append(one_hot)
    return np.concatenate(pieces), forecast_obs, forecast_do


def build_probe_set(
    model: PooledTransformerAdapter,
    probe_traps: Sequence[str],
    feature_traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
    include_trap_features: bool,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in probe_traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, train_length, horizon, noise_scale, intervention_scale)
            feature, _forecast_obs, _forecast_do = direct_rollout_feature(
                model, instance, horizon, feature_traps, include_trap_features
            )
            outcome = instance.intervention.outcome
            true_delta = instance.do_future[:, outcome] - instance.observed_future[:, outcome]
            xs.append(feature)
            ys.append(true_delta.astype(np.float32))
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


def evaluate_direct(instance: TrapInstance, model: PooledTransformerAdapter) -> Dict[str, object]:
    forecast_obs = model.forecast(instance.context, instance.horizon)
    forecast_do = model.forecast(instance.do_context, instance.horizon)
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "pooled_transformer_direct",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_probe(
    instance: TrapInstance,
    model: PooledTransformerAdapter,
    probe,
    model_name: str,
    traps: Sequence[str],
    include_trap_features: bool,
) -> Dict[str, object]:
    feature, forecast_obs, _forecast_do_direct = direct_rollout_feature(
        model, instance, instance.horizon, traps, include_trap_features
    )
    pred_delta = probe.predict(feature[None, :])[0]
    forecast_do = forecast_obs.copy()
    outcome = instance.intervention.outcome
    forecast_do[:, outcome] = forecast_obs[:, outcome] + pred_delta
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": model_name,
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_ridge(instance: TrapInstance) -> Dict[str, object]:
    model = RidgeVARForecaster(lag=12, name="ridge_var_lag12")
    model.fit(instance.context)
    forecast_obs = model.forecast(instance.context, instance.horizon)
    forecast_do = model.forecast(instance.do_context, instance.horizon)
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": model.name,
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_oracle(instance: TrapInstance) -> Dict[str, object]:
    model = OracleSCMForecaster(instance.observed_future, instance.do_future)
    metrics = evaluate_predictions(
        instance,
        model.forecast_observed(instance.horizon),
        model.forecast_do(instance.horizon),
    )
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "oracle_scm",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def write_csv(rows: Sequence[Dict[str, object]], path: Path, fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def write_assets(payload: Dict[str, object], asset_dir: Path, prefix: str) -> None:
    summary = payload["summary"]
    by_model_fields = ["model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS]
    by_trap_fields = ["trap", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS]
    write_csv(summary["by_model"], asset_dir / f"table_{prefix}_by_model.csv", by_model_fields)
    write_csv(summary["by_trap_model"], asset_dir / f"table_{prefix}_by_trap_model.csv", by_trap_fields)
    make_scatter(payload["rows"], asset_dir / f"figure_{prefix}_scatter.png")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="pooled_transformer_local")
    parser.add_argument("--train-seeds", default="0:120")
    parser.add_argument("--probe-seeds", default="0:120")
    parser.add_argument("--test-seeds", default="120:160")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-traps", default=None)
    parser.add_argument("--probe-traps", default=None)
    parser.add_argument("--test-traps", default=None)
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--train-intervention-scale", type=float, default=1.0)
    parser.add_argument("--probe-intervention-scale", type=float, default=1.0)
    parser.add_argument("--test-intervention-scale", type=float, default=1.0)
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--d-model", type=int, default=128)
    parser.add_argument("--nhead", type=int, default=4)
    parser.add_argument("--layers", type=int, default=4)
    parser.add_argument("--ff-mult", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=768)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1e-2)
    parser.add_argument("--gated-ridge", type=float, default=10.0)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--include-ridge", action="store_true")
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = parse_traps(args.traps)
    train_traps = parse_traps(args.train_traps) if args.train_traps else traps
    probe_traps = parse_traps(args.probe_traps) if args.probe_traps else traps
    test_traps = parse_traps(args.test_traps) if args.test_traps else traps
    train_seeds = parse_seeds(args.train_seeds)
    probe_seeds = parse_seeds(args.probe_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        train_traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
        args.train_intervention_scale,
    )
    dim = y_train.shape[1]
    model, train_losses = train_pooled_transformer(
        x=x_train,
        y=y_train,
        dim=dim,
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
        seed=args.seed,
        device=device,
    )

    probe_x, probe_y = build_probe_set(
        model,
        probe_traps,
        traps,
        probe_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.probe_intervention_scale,
        args.include_trap_features,
    )
    ridge_probe = RidgeProbe(ridge=args.probe_ridge).fit(probe_x, probe_y)
    gated_probe = GatedRidgeProbe(
        ridge=args.gated_ridge,
        effect_threshold=args.effect_threshold,
        gate_threshold=args.gate_threshold,
        gate_mode="soft",
    ).fit(probe_x, probe_y)

    rows: List[Dict[str, object]] = []
    for trap in test_traps:
        for seed in test_seeds:
            instance = generate_instance(
                trap,
                seed,
                args.train_length,
                args.horizon,
                args.noise_scale,
                args.test_intervention_scale,
            )
            rows.append(evaluate_direct(instance, model))
            rows.append(
                evaluate_probe(
                    instance,
                    model,
                    ridge_probe,
                    "pooled_transformer_probe_ridge",
                    traps,
                    args.include_trap_features,
                )
            )
            rows.append(
                evaluate_probe(
                    instance,
                    model,
                    gated_probe,
                    "pooled_transformer_probe_gated",
                    traps,
                    args.include_trap_features,
                )
            )
            if args.include_ridge:
                rows.append(evaluate_ridge(instance))
            if args.include_oracle:
                rows.append(evaluate_oracle(instance))

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "probe_seeds": probe_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_traps": train_traps,
            "probe_traps": probe_traps,
            "test_traps": test_traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "train_intervention_scale": args.train_intervention_scale,
            "probe_intervention_scale": args.probe_intervention_scale,
            "test_intervention_scale": args.test_intervention_scale,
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
            "probe_ridge": args.probe_ridge,
            "gated_ridge": args.gated_ridge,
            "gate_threshold": args.gate_threshold,
            "effect_threshold": args.effect_threshold,
            "include_trap_features": args.include_trap_features,
            "include_ridge": args.include_ridge,
            "include_oracle": args.include_oracle,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "probe_examples": int(len(probe_x)),
            "probe_feature_dim": int(probe_x.shape[1]),
        },
        "rows": rows,
        "summary": summarize(rows),
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    fig_path = asset_dir / f"{args.run_id}_scatter.png"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    make_scatter(rows, fig_path)
    write_assets(payload, asset_dir, args.run_id)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")
    print(f"Probe examples: {payload['training']['probe_examples']}")


if __name__ == "__main__":
    main()
