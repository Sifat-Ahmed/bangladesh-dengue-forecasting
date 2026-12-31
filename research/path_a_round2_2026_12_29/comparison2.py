"""Matched lag inputs, inner rolling selection and median-centered residuals."""

import numpy as np
import pandas as pd
from previous import (
    MONTHS,
    A,
    Panel,
    Q,
    design,
    detail,
    fixed,
    offset_population,
    residual_dist,
    uniform,
)

GRID = (1, 10, 100)
TIE_TOL = 1e-12


def inputs(d: Panel, name: str, h: int, t: int, scale: str) -> tuple[A, A, A, A]:
    if name not in ("history", "index") or scale not in ("raw", "rate", "shifted"):
        raise ValueError("Invalid comparison")
    x, start, _ = design(d, name, h)
    origin = t - h
    if origin < start + 5 or t >= len(d.y):
        raise ValueError("Require six training months")
    population = offset_population(MONTHS[origin])
    if scale != "raw":
        # Vintage known at THIS origin is held fixed throughout this fit.
        millions = population / 1e6
        obs = d.y[: origin + 1]
        z = (
            np.log1p(obs / millions)
            if scale == "rate"
            else np.log1p(obs) - np.log(millions)
        )
        a = np.arange(start, t + 1) - h
        x[start : t + 1, :, 4] = z[a]
        x[start : t + 1, :, 5] = np.stack([z[a - j] for j in range(6)]).mean(axis=0)
    train = slice(start, origin + 1)
    return x[train], d.y[train], x[t], population


def select(loss: A, t: int, h: int) -> tuple[int, A, int]:
    """Match ridge selection on realized validation months. Accept monthly MSE or month × division squared errors."""
    begin = max(10 + 2 * h, t - h - 11)
    part = loss[begin : t - h + 1]
    if len(part) == 0 or not np.isfinite(part).all() or (part < 0).any():
        raise ValueError("Incomplete inner validation targets")
    scores = np.sqrt(part.mean(axis=0)).reshape(len(GRID), -1).mean(axis=1)
    return GRID[int(np.argmin(scores))], scores, len(part)


def centered(y: A, p: A, t: int, h: int) -> tuple[A, A, int]:
    """Remove the lower empirical median in standardized log space, preserving relative signed tails."""
    stop = t - h + 1
    cal = slice(max(18, stop - 12), stop)
    e = np.log1p(y[cal]) - np.log1p(p[cal])
    if not len(e) or not np.isfinite(e).all():
        raise ValueError("No calibration history")
    scales = np.sqrt(((e**2).sum(axis=0) + 6 * np.mean(e**2)) / (len(e) + 6))
    scales = np.maximum(scales, 1e-8)
    normalized = (e / scales).ravel()
    shift = np.quantile(normalized, 0.5, method="inverted_cdf")
    e = (normalized[:, None] - shift) * scales
    samples = np.maximum(0, np.expm1(np.log1p(p[t]) + e))
    samples = np.where(e == 0, p[t], samples)
    quantiles = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
    below = (samples < y[t] - TIE_TOL).sum(axis=0)
    ties = (np.abs(samples - y[t]) <= TIE_TOL).sum(axis=0)
    rank = (below + uniform(t, h) * (ties + 1)) / (len(samples) + 1)
    return quantiles, rank, len(samples)


def ridge_checks(d: Panel) -> pd.DataFrame:
    rows = []
    for h in (1, 2, 3):
        for name in ("history", "index"):
            p = fixed(d, name, h).point
            for t in range(24, len(d.y)):
                q, u, n = residual_dist(d.y, p, t, h, scaled=True)
                rows.append(detail("scaled_" + name, h, t, d.y[t], p[t], q, u, ncal=n))
                q, u, n = centered(d.y, p, t, h)
                rows.append(
                    detail("centered_" + name, h, t, d.y[t], p[t], q, u, ncal=n)
                )
    return pd.concat(rows, ignore_index=True)
