from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Optional

import numpy as np


@dataclass
class ChronosUnivariateForecaster:
    model_id: str = "amazon/chronos-t5-tiny"
    device_map: str = "cpu"
    num_samples: int = 20
    name: str = "chronos_t5_tiny_univariate"

    def fit(self, series: np.ndarray) -> "ChronosUnivariateForecaster":
        self.dim_ = series.shape[1]
        self.pipeline_ = _load_chronos(self.model_id, self.device_map)
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        import torch

        inputs = [torch.tensor(context[:, j], dtype=torch.float32) for j in range(context.shape[1])]
        samples = self.pipeline_.predict(
            inputs=inputs,
            prediction_length=horizon,
            num_samples=self.num_samples,
        )
        arr = samples.detach().cpu().numpy()
        # Expected shape for batched input: [batch, num_samples, horizon].
        # Older/special cases may return [num_samples, horizon] for a single
        # series, so normalize to the batched shape.
        if arr.ndim == 2:
            arr = arr[None, :, :]
        pred = np.median(arr, axis=1)
        return pred.T


@lru_cache(maxsize=4)
def _load_chronos(model_id: str, device_map: str):
    try:
        import torch
        from chronos import ChronosPipeline
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "Chronos wrapper requires `pip install chronos-forecasting torch`."
        ) from exc

    dtype = torch.bfloat16 if device_map != "cpu" and torch.cuda.is_available() else torch.float32
    return ChronosPipeline.from_pretrained(model_id, device_map=device_map, torch_dtype=dtype)


@dataclass
class MoiraiMultivariateForecaster:
    model_id: str = "Salesforce/moirai-1.0-R-small"
    device: str = "auto"
    num_samples: int = 100
    patch_size: int | str = "auto"
    batch_size: int = 16
    context_length: Optional[int] = None
    freq: str = "h"
    name: str = "moirai_1_0_R_small_multivariate"

    def fit(self, series: np.ndarray) -> "MoiraiMultivariateForecaster":
        self.dim_ = int(series.shape[1])
        self.module_ = _load_moirai(self.model_id)
        return self

    def forecast(self, context: np.ndarray, horizon: int) -> np.ndarray:
        import pandas as pd
        from gluonts.dataset.common import ListDataset
        from uni2ts.model.moirai import MoiraiForecast

        if not hasattr(self, "module_"):
            self.fit(context)

        context_length = int(self.context_length or context.shape[0])
        model = MoiraiForecast(
            module=self.module_,
            prediction_length=int(horizon),
            target_dim=int(context.shape[1]),
            feat_dynamic_real_dim=0,
            past_feat_dynamic_real_dim=0,
            context_length=context_length,
            patch_size=self.patch_size,
            num_samples=int(self.num_samples),
        )
        predictor = model.create_predictor(batch_size=int(self.batch_size), device=self.device)
        dataset = ListDataset(
            [
                {
                    "start": pd.Period("2000-01-01 00:00", freq=self.freq),
                    "target": np.asarray(context, dtype=np.float32).T,
                }
            ],
            freq=self.freq,
            one_dim_target=False,
        )
        forecast = next(iter(predictor.predict(dataset)))
        return _samples_to_median(np.asarray(forecast.samples), horizon, context.shape[1])


def _samples_to_median(samples: np.ndarray, horizon: int, dim: int) -> np.ndarray:
    if samples.ndim == 3:
        median = np.median(samples, axis=0)
        if median.shape == (horizon, dim):
            return median.astype(float)
        if median.shape == (dim, horizon):
            return median.T.astype(float)
    if samples.ndim == 2:
        if samples.shape == (horizon, dim):
            return samples.astype(float)
        if samples.shape == (dim, horizon):
            return samples.T.astype(float)
    raise RuntimeError(
        f"Unexpected Moirai sample shape {samples.shape}; expected samples over "
        f"({horizon}, {dim}) or ({dim}, {horizon})."
    )


@lru_cache(maxsize=2)
def _load_moirai(model_id: str):
    try:
        from uni2ts.model.moirai import MoiraiModule
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "Moirai wrapper requires `pip install uni2ts gluonts lightning`."
        ) from exc

    return MoiraiModule.from_pretrained(model_id)
