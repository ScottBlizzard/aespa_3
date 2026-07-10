from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from evaluate_fig1 import make_scatter, summarize, write_markdown
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from forecasters import OracleSCMForecaster, RidgeVARForecaster
from metrics import evaluate_predictions


def parse_seeds(spec: str) -> List[int]:
    if ":" in spec:
        start, stop = [int(x) for x in spec.split(":", 1)]
        return list(range(start, stop))
    return [int(x) for x in spec.split(",") if x.strip()]


def last_window(series: np.ndarray, lag: int) -> np.ndarray:
    if len(series) < lag:
        pad = np.repeat(series[:1], lag - len(series), axis=0)
        return np.vstack([pad, series])
    return series[-lag:]


def make_lagged_windows(series: np.ndarray, lag: int) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for t in range(lag, len(series)):
        xs.append(series[t - lag : t])
        ys.append(series[t])
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


def build_observational_training_set(
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    lag: int,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, train_length, horizon, noise_scale)
            x, y = make_lagged_windows(instance.context, lag)
            xs.append(x)
            ys.append(y)
    return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0)


class RidgeProbe:
    def __init__(self, ridge: float = 1e-2):
        self.ridge = ridge

    def fit(self, x: np.ndarray, y: np.ndarray) -> "RidgeProbe":
        self.mean_ = x.mean(axis=0, keepdims=True)
        self.std_ = x.std(axis=0, keepdims=True) + 1e-6
        xz = (x - self.mean_) / self.std_
        x_aug = np.column_stack([xz, np.ones(len(xz))])
        reg = self.ridge * np.eye(x_aug.shape[1])
        reg[-1, -1] = 0.0
        self.coef_ = np.linalg.solve(x_aug.T @ x_aug + reg, x_aug.T @ y)
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        xz = (x - self.mean_) / self.std_
        x_aug = np.column_stack([xz, np.ones(len(xz))])
        return x_aug @ self.coef_


def import_torch():
    try:
        import torch
        from torch import nn
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "evaluate_representation_probe.py requires PyTorch. "
            "Install torch in the experiment environment first."
        ) from exc
    return torch, nn


def make_tcn_classes():
    torch, nn = import_torch()

    class WindowTCN(nn.Module):
        def __init__(self, dim: int, hidden: int, levels: int, dropout: float):
            super().__init__()
            layers = []
            in_channels = dim
            for level in range(levels):
                dilation = 2**level
                layers.extend(
                    [
                        nn.Conv1d(
                            in_channels,
                            hidden,
                            kernel_size=3,
                            padding=dilation,
                            dilation=dilation,
                        ),
                        nn.GELU(),
                        nn.Dropout(dropout),
                    ]
                )
                in_channels = hidden
            self.net = nn.Sequential(*layers)
            self.pool = nn.AdaptiveAvgPool1d(1)
            self.head = nn.Linear(hidden, dim)

        def encode(self, x):
            y = x.transpose(1, 2)
            y = self.net(y)
            return self.pool(y).squeeze(-1)

        def forward(self, x):
            return self.head(self.encode(x))

    return torch, WindowTCN


class TCNForecasterAdapter:
    name = "tcn_direct"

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


def resolve_device(spec: str) -> str:
    torch, _ = import_torch()
    if spec == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if spec == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Requested CUDA, but torch.cuda.is_available() is false.")
    return spec


def train_tcn(
    x: np.ndarray,
    y: np.ndarray,
    dim: int,
    lag: int,
    hidden: int,
    levels: int,
    dropout: float,
    epochs: int,
    batch_size: int,
    lr: float,
    weight_decay: float,
    seed: int,
    device: str,
) -> Tuple[TCNForecasterAdapter, List[float]]:
    torch, WindowTCN = make_tcn_classes()
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = WindowTCN(dim=dim, hidden=hidden, levels=levels, dropout=dropout).to(device)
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
    return TCNForecasterAdapter(model=model, lag=lag, device=device), losses


def direct_rollout_feature(
    tcn: TCNForecasterAdapter,
    instance: TrapInstance,
    horizon: int,
    traps: Sequence[str],
    include_trap_features: bool,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    z_obs = tcn.encode(instance.context)
    z_do = tcn.encode(instance.do_context)
    forecast_obs = tcn.forecast(instance.context, horizon)
    forecast_do = tcn.forecast(instance.do_context, horizon)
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
    tcn: TCNForecasterAdapter,
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    include_trap_features: bool,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, train_length, horizon, noise_scale)
            feature, _forecast_obs, _forecast_do = direct_rollout_feature(
                tcn, instance, horizon, traps, include_trap_features
            )
            outcome = instance.intervention.outcome
            true_delta = instance.do_future[:, outcome] - instance.observed_future[:, outcome]
            xs.append(feature)
            ys.append(true_delta.astype(np.float32))
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


def evaluate_tcn_direct(instance: TrapInstance, tcn: TCNForecasterAdapter) -> Dict[str, object]:
    forecast_obs = tcn.forecast(instance.context, instance.horizon)
    forecast_do = tcn.forecast(instance.do_context, instance.horizon)
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "tcn_direct",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_tcn_probe(
    instance: TrapInstance,
    tcn: TCNForecasterAdapter,
    probe: RidgeProbe,
    traps: Sequence[str],
    include_trap_features: bool,
) -> Dict[str, object]:
    feature, forecast_obs, _forecast_do_direct = direct_rollout_feature(
        tcn, instance, instance.horizon, traps, include_trap_features
    )
    pred_delta = probe.predict(feature[None, :])[0]
    forecast_do = forecast_obs.copy()
    forecast_do[:, instance.intervention.outcome] = (
        forecast_obs[:, instance.intervention.outcome] + pred_delta
    )
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "tcn_probe_ridge",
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="representation_probe_local")
    parser.add_argument("--train-seeds", default="0:60")
    parser.add_argument("--probe-seeds", default="0:60")
    parser.add_argument("--test-seeds", default="60:80")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--hidden", type=int, default=96)
    parser.add_argument("--levels", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1e-2)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--include-ridge", action="store_true")
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    train_seeds = parse_seeds(args.train_seeds)
    probe_seeds = parse_seeds(args.probe_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
    )
    dim = y_train.shape[1]
    tcn, train_losses = train_tcn(
        x=x_train,
        y=y_train,
        dim=dim,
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

    probe_x, probe_y = build_probe_set(
        tcn,
        traps,
        probe_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.include_trap_features,
    )
    probe = RidgeProbe(ridge=args.probe_ridge).fit(probe_x, probe_y)

    rows: List[Dict[str, object]] = []
    for trap in traps:
        for seed in test_seeds:
            instance = generate_instance(trap, seed, args.train_length, args.horizon, args.noise_scale)
            rows.append(evaluate_tcn_direct(instance, tcn))
            rows.append(evaluate_tcn_probe(instance, tcn, probe, traps, args.include_trap_features))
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
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")
    print(f"Probe examples: {payload['training']['probe_examples']}")


if __name__ == "__main__":
    main()
