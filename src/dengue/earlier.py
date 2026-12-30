"""Earlier benchmarks reconstructed from declared equations, not archived numbers."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from climate_mechanism import lagged_climate_features

from .data import load_national
from .experiments import save
from .fitting import metrics


def earlier_benchmarks(root: Path, out: Path) -> None:
    series = load_national(root)
    y = np.log1p(series.cases)
    t = np.arange(len(y))
    phase = 2 * np.pi * series.dates.month.to_numpy() / 12
    x = np.column_stack(
        [np.ones(len(y)), t / 12]
        + [f(k * phase) for k in (1, 2) for f in (np.sin, np.cos)]
    )
    train = series.dates.year <= 2023
    test = ~train
    coef = np.linalg.lstsq(x[train], y[train], rcond=None)[0]
    fourier = np.expm1(np.clip(x[test] @ coef, 0, 20))
    naive = np.tile(series.cases[series.dates.year == 2023], 2)
    lagged = np.column_stack([x[12:], y[:-12]])
    lagcoef = np.linalg.lstsq(lagged[:48], y[12:60], rcond=None)[0]
    history = list(y[:60])
    for i in range(60, len(y)):
        history.append(float(np.clip(np.r_[x[i], history[i - 12]] @ lagcoef, 0, 20)))
    rows, predictions = [], []
    for name, value in (
        ("seasonal_naive", naive),
        ("fourier_trend", fourier),
        ("fourier_lag12_recursive", np.expm1(history[60:])),
    ):
        p = pd.DataFrame(
            {
                "division": "National",
                "date": series.dates[test],
                "actual": series.cases[test],
                "predicted": value,
                "clipped": False,
            }
        )
        rows.append(dict(model=name, **metrics(p)))
        predictions.append(p.assign(family=name))
    save(pd.DataFrame(rows), out, "benchmark_metrics_heldout_2024_2025.csv")
    save(pd.concat(predictions), out, "benchmark_predictions_2024_2025.csv")
    synthetic(out)


def synthetic(out: Path) -> None:
    """Fixed-seed predictive recovery with corrected kernel and monthly rain units."""
    rng = np.random.default_rng(20260909)
    month = np.arange(96)
    temp = 26.5 + 3.2 * np.sin(2 * np.pi * (month - 3) / 12) + rng.normal(0, 0.35, 96)
    rain = np.maximum(
        0, 210 + 180 * np.sin(2 * np.pi * (month - 5) / 12) + rng.normal(0, 36, 96)
    )
    climate = np.log1p(lagged_climate_features(temp, rain, rain_scale_mm=300))[3:]
    trend = np.arange(len(climate)) / 12

    def trajectory(p: np.ndarray) -> np.ndarray:
        values = []
        previous = 7.0
        for c, t in zip(climate, trend, strict=True):
            previous = p[0] + p[1] * previous + p[2] * c + p[3] * t
            values.append(previous)
        return np.asarray(values)

    truth = np.array([3.0, 0.3, 0.16, 0.025])
    y = trajectory(truth) + rng.normal(0, 0.12, len(climate))

    def residual(p: np.ndarray) -> np.ndarray:
        return trajectory(p)[:69] - y[:69]

    res = least_squares(
        residual,
        [3, 0.2, 0.1, 0],
        bounds=([-20, 0, 0, -1], [20, 0.98, 5, 1]),
    )
    pred = trajectory(res.x)[69:]
    rmse = float(np.sqrt(np.mean((pred - y[69:]) ** 2)))
    save(
        pd.DataFrame(
            [
                {
                    "optimizer_success": res.success,
                    "heldout_log_correlation": float(np.corrcoef(y[69:], pred)[0, 1]),
                    "heldout_log_rmse": rmse,
                    "truth_phi": truth[1],
                    "fit_phi": res.x[1],
                    "truth_beta_climate": truth[2],
                    "fit_beta_climate": res.x[2],
                    "rain_scale_mm_month": 300,
                    "seed": 20260909,
                }
            ]
        ),
        out,
        "synthetic_recovery_v0_3.csv",
    )
    if not res.success or rmse >= 1:
        raise RuntimeError("Synthetic predictive recovery failed")
