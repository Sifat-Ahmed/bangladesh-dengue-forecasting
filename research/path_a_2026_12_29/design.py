"""Direct rolling forecasts. Every index is a target month starting January 2022."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from climate_mechanism import temperature_vectorial_kernel as thermal
from dengue.data import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE.parent / "paper_2026_12_28/tables"
MONTHS = pd.date_range("2022-01-01", "2025-10-01", freq="MS").strftime("%Y-%m").tolist()
DIV = (
    "Barishal",
    "Chattogram",
    "Dhaka",
    "Khulna",
    "Mymensingh",
    "Rajshahi",
    "Rangpur",
    "Sylhet",
)
A = NDArray[np.float64]
LAGS = {"main": (0, 0, 0, 1), "prior": (1, 2, 0, 1), "shift": (1, 1, 1, 2)}


@dataclass
class Panel:
    y: A
    weather: A


@dataclass
class PathFit:
    point: A
    smear: A
    choice: dict[int, str]
    last_train: dict[int, int]


def matrix(frame: pd.DataFrame, key: str) -> A:
    x = frame.pivot(index="month", columns="division", values=key)
    if list(x.index) != MONTHS or tuple(x.columns) != DIV or x.isna().any().any():
        raise ValueError("Missing month or division")
    return x.to_numpy(float, copy=True)


def load(source: str = "forward", site: str = "power") -> Panel:
    f = FROZEN / "panel.csv"
    if (
        sha256(f)
        != json.loads((FROZEN / "manifest.json").read_text())["outputs"]["panel.csv"]
    ):
        raise ValueError("Panel hash changed")
    base = pd.read_csv(f).query("source==@source")
    y = matrix(base, "admissions")
    if site == "power":
        lock = json.loads((ROOT / "config/input_hashes.json").read_text())
        k = []
        for div in DIV:
            name = f"data/raw/nasa_{div.lower()}_daily.csv"
            if sha256(ROOT / name) != lock[name]:
                raise ValueError(name)
            df = pd.read_csv(ROOT / name, index_col=0, parse_dates=True)
            temp = df.loc["2022-01-01":"2025-10-31"].iloc[:, 0]
            if (
                not temp.index.equals(pd.date_range("2022-01-01", "2025-10-31"))
                or temp.isna().any()
            ):
                raise ValueError("Missing day")
            k.append(temp.map(thermal).resample("MS").mean().to_numpy())
        daily = np.stack(k, axis=1)
        dtr = np.full_like(y, np.nan)
    elif site in ("monthly", "headquarters"):
        base = pd.read_csv(HERE / "inputs/era5" / f"{site}.csv")
        daily = matrix(base, "daily_mean_kernel")
        dtr = matrix(base, "dtr_c")
    else:
        raise ValueError(site)
    t, r, rh, w = [
        matrix(base, c)
        for c in ["temperature_c", "rain_mm", "humidity_percent", "wind_ms"]
    ]
    month = np.vectorize(thermal, otypes=[float])(t)
    return Panel(y, np.stack((t, r, rh, w, daily, month, dtr), axis=2))


def design(d: Panel, model: str, h: int, lag: str = "main") -> tuple[A, int, int]:
    """Return target-indexed columns without intercepts, first target, and admission gap."""
    if h not in [1, 2, 3]:
        raise ValueError(h)
    delay = int(model.startswith("lag_admit_"))
    name = model.removeprefix("lag_admit_")
    if name == "older":
        name, lag = "index", "shift"
    first = 5 + h + delay
    target = np.arange(first, len(d.y))
    origin = target - h
    a = origin - delay
    phase = 2 * np.pi * (target % 12 + 1) / 12
    cols = [
        np.broadcast_to(f(j * phase)[:, None], (len(target), 8))
        for j in (1, 2)
        for f in (np.sin, np.cos)
    ]
    z = np.log1p(d.y)
    cols += [z[a], np.stack([z[a - i] for i in range(6)]).mean(axis=0)]
    i, j, k, l = LAGS[lag]
    met = d.weather
    t = met[origin - i, :, 0]
    r = met[origin - j, :, 1]
    rh = met[origin - k, :, 2]
    w = met[origin - l, :, 3]
    ker = met[origin - i, :, 5]
    daily = met[origin - i, :, 4]
    rain = 30 + r * np.exp(-r / 300)
    main = np.log1p(ker * rain)
    index_day = np.log1p(daily * rain)
    extra = {
        "history": [],
        "weather": [t, r, rh, w, t * t, rh * rh],
        "index": [main, rh, w],
        "year": [
            main,
            rh,
            w,
            np.broadcast_to(((target >= 12) & (target < 24))[:, None], t.shape).astype(
                float
            ),
        ],
        "thermal": [ker, rh, w],
        "rain": [rain, rh, w],
        "lograin": [np.log1p(r), rh, w],
        "linear": [t, rh, w],
        "rawrain": [r, rh, w],
        "daily": [index_day, rh, w],
        "aux": [rh, w],
        "both": [t, np.log1p(r), rh, w],
        "paired": [main, rh],
        "paired_daily": [index_day, rh],
        "dtr": [main, rh, met[origin - i, :, 6]],
        "t_only": [ker],
        "r_only": [rain],
        "log_only": [np.log1p(r)],
        "distributed": [rh, w]
        + [
            np.log1p(
                met[origin - b, :, 5]
                * (30 + met[origin - b, :, 1] * np.exp(-met[origin - b, :, 1] / 300))
            )
            for b in range(3)
        ],
    }
    values = np.stack(cols + extra[name], axis=2)
    if not np.isfinite(values).all():
        raise ValueError("Invalid predictor")
    out = np.full((len(d.y), 8, values.shape[-1]), np.nan)
    out[first:] = values
    return out, first, delay


def ridge(x: A, y: A, future: A, alpha: float) -> tuple[A, float]:
    n = len(y)
    xy = np.column_stack([np.tile(np.eye(8), (n, 1)), x.reshape(n * 8, -1)])
    test = np.column_stack([np.eye(8), future])
    avg = xy.mean(axis=0)
    scale = xy.std(axis=0)
    scale[scale < 1e-12] = 1
    std = (xy - avg) / scale
    z = np.log1p(y.ravel())
    coef = np.linalg.solve(
        std.T @ std + alpha * np.eye(std.shape[1]), std.T @ (z - z.mean())
    )
    pred = z.mean() + ((test - avg) / scale) @ coef
    smear = np.mean(np.exp(z - z.mean() - std @ coef))
    return np.expm1(np.clip(pred, 0, 20)), float(smear)


def fixed(
    d: Panel, model: str, h: int, lag: str = "main", alpha: float = 10
) -> PathFit:
    x, start, delay = design(d, model, h, lag)
    fit = PathFit(np.full_like(d.y, np.nan), np.full(len(d.y), np.nan), {}, {})
    for t in range(start + h + delay + 5, len(x)):
        end = t - h - delay
        train = slice(start, end + 1)
        fit.point[t], fit.smear[t] = ridge(x[train], d.y[train], x[t], alpha)
        fit.choice[t] = f"{'shift' if model == 'older' else lag}/{alpha:g}"
        fit.last_train[t] = end
    return fit


def missing_weather(d: Panel, h: int) -> A:
    """Withhold just the latest month at prediction time. Older training rows are complete."""
    x, start, _ = design(d, "index", h)
    pred = np.full_like(d.y, np.nan)
    for t in range(24, len(d.y)):
        origin = t - h
        training = slice(start, origin + 1)
        # Use the previous year's temperature/rain combination and humidity, retain known wind.
        current = x[t].copy()
        current[:, 6:8] = x[t - 12, :, 6:8]
        pred[t], _ = ridge(x[training], d.y[training], current, 10)
    return pred


def tune(d: Panel, model: str, h: int) -> PathFit:
    """Compare a fixed grid on past direct forecasts. Each inner fit also observes h."""
    if model not in (
        "history",
        "index",
        "weather",
        "daily",
        "rain",
        "lograin",
        "thermal",
        "linear",
        "both",
    ):
        raise ValueError(model)
    options = [
        fixed(d, model, h, l, a)
        for l in (["main"] if model == "history" else LAGS)
        for a in (1, 10, 100)
    ]
    out = PathFit(np.full_like(d.y, np.nan), np.full(len(d.y), np.nan), {}, {})
    # Require at least six trainable months for each inner fit. Use only known outcomes.
    for t in range(24, len(d.y)):
        inner = slice(max(5 + h + 5 + h, t - h - 11), t - h + 1)

        def loss(f: PathFit, inner: slice = inner) -> float:
            err = np.log1p(d.y[inner]) - np.log1p(f.point[inner])
            return float(np.mean(np.sqrt(np.mean(err * err, axis=0))))

        best = min(options, key=loss)
        out.point[t], out.smear[t] = best.point[t], best.smear[t]
        out.choice[t], out.last_train[t] = best.choice[t], best.last_train[t]
    return out
