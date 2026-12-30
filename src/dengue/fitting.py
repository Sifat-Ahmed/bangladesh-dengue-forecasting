"""Shared ridge fitting and recursive prediction with explicit train boundaries."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from climate_mechanism import climate_suitability

from .data import Series


@dataclass(frozen=True)
class Spec:
    family: str
    alpha: float = 10.0
    lags: tuple[int, int, int, int] = (1, 1, 1, 2)
    scale: float = 300.0
    h0: float = 30.0
    decay: float = 0.9
    q: float = 0.0
    switch_2025: float = 0.0


def switch_value(year: int, scenario_2025: float) -> float:
    """2025 value is a sensitivity scenario, not a measured probability."""
    if year == 2025:
        return scenario_2025
    if year == 2026:
        return 1.0 - scenario_2025
    return float(year in (2019, 2023))


def features(
    series: Series,
    i: int,
    history: list[float],
    memory: NDArray[np.float64],
    spec: Spec,
    divisions: tuple[str, ...],
) -> list[float]:
    phase = 2 * np.pi * series.dates[i].month / 12
    seasonal = [float(f(k * phase)) for k in (1, 2) for f in (np.sin, np.cos)]
    # Sum-to-zero-style fallback: unseen divisions receive the training mean FE.
    effects = [float(series.division == d) for d in divisions]
    if series.division not in divisions:
        effects = [1 / len(divisions)] * len(divisions)
    row = [1.0] + effects + seasonal
    if "state" in spec.family or "memory" in spec.family:
        row += [history[-1], float(np.mean(history[-6:]))]
    if "climate" in spec.family:
        tl, rl, hl, wl = spec.lags
        t, r = series.climate[i - tl, 0], series.climate[i - rl, 1]
        h, w = series.climate[i - hl, 2], series.climate[i - wl, 3]
        if "kernel" in spec.family:
            row += [
                float(np.log1p(climate_suitability(t, r, spec.scale, spec.h0))),
                h,
                w,
            ]
        else:
            row += [t, r, h, w, t * t, h * h]
    if "switch" in spec.family:
        value = switch_value(series.dates[i].year, spec.switch_2025)
        row += [value]
        if "shape" in spec.family:
            row += [value * x for x in seasonal]
    if "memory" in spec.family:
        hom = float(memory @ series.shares[i])
        row += [hom, float(memory.sum() - hom)]
    return row


@dataclass
class Fit:
    spec: Spec
    divisions: tuple[str, ...]
    mean: NDArray[np.float64]
    sd: NDArray[np.float64]
    coef: NDArray[np.float64]
    switch_identifiable: bool


def fit(series: list[Series], end: str, spec: Spec) -> Fit:
    divisions = tuple(s.division for s in series)
    x, y, switches = [], [], []
    for s in series:
        history: list[float] = []
        memory = np.zeros(4)
        for i, date in enumerate(s.dates):
            if date > pd.Timestamp(end):
                break
            if i >= 6:
                x.append(features(s, i, history, memory, spec, divisions))
                y.append(np.log1p(s.cases[i]))
                switches.append(switch_value(date.year, spec.switch_2025))
            history.append(float(np.log1p(s.cases[i])))
            memory = spec.decay * memory + s.shares[i] * s.cases[i] / 10000
    a = np.asarray(x)
    if len(a) == 0:
        raise ValueError("No fitting rows")
    mean, sd = a.mean(axis=0), a.std(axis=0)
    mean[0], sd[0] = 0, 1
    sd[sd < 1e-12] = 1
    z = (a - mean) / sd
    penalty = np.eye(z.shape[1]) * spec.alpha
    penalty[0, 0] = 0
    coef = np.linalg.solve(z.T @ z + penalty, z.T @ np.asarray(y))
    return Fit(spec, divisions, mean, sd, coef, len(set(switches)) > 1)


def predict(model: Fit, series: list[Series], start: str, end: str) -> pd.DataFrame:
    rows = []
    for s in series:
        history: list[float] = []
        memory = np.zeros(4)
        for i, date in enumerate(s.dates):
            if date > pd.Timestamp(end):
                break
            if date < pd.Timestamp(start):
                log_case = float(np.log1p(s.cases[i]))
            else:
                if i < 6:
                    raise ValueError("Six-month observed warmup required")
                x = np.asarray(
                    features(s, i, history, memory, model.spec, model.divisions)
                )
                eta = float(((x - model.mean) / model.sd) @ model.coef)
                # Fixed numerical guard, recorded per prediction; never silently hide instability.
                clipped = eta < 0 or eta > 20
                case = float(np.expm1(np.clip(eta, 0, 20)))
                if model.spec.q:
                    case *= max(0.05, 1 - model.spec.q * float(memory @ s.shares[i]))
                log_case = float(np.log1p(case))
                rows.append(
                    {
                        "division": s.division,
                        "date": date,
                        "actual": s.cases[i],
                        "predicted": case,
                        "clipped": clipped,
                    }
                )
            history.append(log_case)
            memory = (
                model.spec.decay * memory + s.shares[i] * np.expm1(log_case) / 10000
            )
    return pd.DataFrame(rows)


def metrics(pred: pd.DataFrame) -> dict[str, float]:
    actual = pred.actual.to_numpy(dtype=float)
    predicted = pred.predicted.to_numpy(dtype=float)
    error = np.log1p(actual) - np.log1p(predicted)
    per_group = [
        float(np.sqrt(np.mean((np.log1p(g.actual) - np.log1p(g.predicted)) ** 2)))
        for _, g in pred.groupby("division")
    ]
    return {
        "log_rmse": float(np.sqrt(np.mean(error**2))),
        "macro_log_rmse": float(np.mean(per_group)),
        "rmse": float(np.sqrt(np.mean((actual - predicted) ** 2))),
        "r": float(np.corrcoef(actual, predicted)[0, 1])
        if actual.std() and predicted.std()
        else float("nan"),
        "actual_total": float(actual.sum()),
        "predicted_total": float(predicted.sum()),
        "total_bias_pct": float(100 * (predicted.sum() / actual.sum() - 1)),
        "clipped_predictions": float(pred.clipped.sum()),
    }
