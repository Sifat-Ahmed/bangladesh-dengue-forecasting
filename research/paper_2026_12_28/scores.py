"""Summaries and paired month-block resampling for the fixed historical replay."""

import numpy as np
import pandas as pd

PAIRS = [
    ("history", "last_month"),
    ("history", "last_year"),
    ("weather_history", "history"),
    ("suitability_history", "history"),
    ("weather_delayed", "history"),
    ("suitability_delayed", "history"),
    ("weather_switch", "weather"),
    ("weather_history_switch", "weather_history"),
    ("suitability_history_switch", "suitability_history"),
]


def summary(rows: pd.DataFrame) -> pd.DataFrame:
    groups = []
    for (source, model), df in rows.groupby(["source", "model"]):
        if df[["actual", "prediction", "low", "high"]].isna().any().any():
            raise ValueError("Scores require complete observations and interval bounds")
        raw = df.prediction - df.actual
        sq = (np.log1p(df.prediction) - np.log1p(df.actual)) ** 2
        macro = np.sqrt(sq.groupby(df.division).mean()).mean()
        misses = (df.low - df.actual).clip(lower=0) + (df.actual - df.high).clip(
            lower=0
        )
        width = df.high - df.low
        groups.append(
            {
                "source": source,
                "model": model,
                "n": len(df),
                "macro_log_rmse": macro,
                "mae": raw.abs().mean(),
                "bias_pct": 100 * raw.sum() / df.actual.sum()
                if df.actual.sum()
                else np.nan,
                "coverage": (misses == 0).mean(),
                "mean_width": width.mean(),
                "interval_score": (width + 10 * misses).mean(),
            }
        )
    return pd.DataFrame(groups)


def paired_differences(
    rows: pd.DataFrame, model: str, baseline: str, block: int
) -> dict[str, float]:
    """Resample whole time blocks, synchronously across models and all divisions."""
    if rows.source.nunique() != 1:
        raise ValueError("Compare one source at a time")
    errors = []
    targets = []
    for name in [model, baseline]:
        part = rows.loc[rows.model == name].copy()
        part["squared"] = (np.log1p(part.prediction) - np.log1p(part.actual)) ** 2
        targets.append(part.pivot(index="month", columns="division", values="actual"))
        errors.append(
            part.pivot(index="month", columns="division", values="squared").to_numpy(
                float
            )
        )
    if not targets[0].equals(targets[1]) or not np.isfinite(np.stack(errors)).all():
        raise ValueError("Mismatched outcomes, origins or divisions")
    n = len(targets[0])
    if not 1 <= block <= n:
        raise ValueError("Invalid block length")
    rng = np.random.default_rng(20261228)
    start = rng.integers(n, size=(4000, (n + block - 1) // block, 1))
    indices = ((start + np.arange(block)) % n).reshape(4000, -1)[:, :n]
    samples, estimate = [], []
    for err in errors:
        samples.append(np.sqrt(err[indices].mean(axis=1)).mean(axis=1))
        estimate.append(np.sqrt(err.mean(axis=0)).mean())
    low, high = np.quantile(samples[0] - samples[1], [0.025, 0.975])
    return {
        "delta": float(estimate[0] - estimate[1]),
        "lower": float(low),
        "upper": float(high),
        "wins": int((errors[0].mean(axis=1) < errors[1].mean(axis=1)).sum()),
        "months": n,
    }


def tables(rows: pd.DataFrame) -> dict[str, pd.DataFrame]:
    evaluation = rows[rows.period == "evaluation"].copy()
    years = [
        summary(g).assign(year=y)
        for y, g in evaluation.groupby(evaluation.month.str[:4])
    ]
    by_division = [
        summary(g).assign(division=d) for d, g in evaluation.groupby("division")
    ]
    pairs = [
        {
            "source": s,
            "model": a,
            "baseline": b,
            "block": block,
            **paired_differences(g, a, b, block),
        }
        for s, g in evaluation.groupby("source")
        for a, b in PAIRS
        for block in (2, 3, 6)
    ]
    return {
        "scores": summary(evaluation),
        "years": pd.concat(years),
        "divisions": pd.concat(by_division),
        "paired": pd.DataFrame(pairs),
    }
