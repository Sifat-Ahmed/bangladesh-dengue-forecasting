"""Paired year-stratified bootstrap and point/interval summaries."""

from functools import lru_cache

import numpy as np
import pandas as pd
from design import A
from numpy.typing import NDArray


@lru_cache
def blocks(length: int) -> NDArray[np.int64]:
    """Non-wrapping moving blocks sampled separately within each calendar year."""
    if length not in (2, 3, 6):
        raise ValueError(length)
    rng = np.random.default_rng(29122026)
    parts = []
    for start, n in [(0, 12), (12, 10)]:
        first = rng.integers(
            start, start + n - length + 1, (4000, (n + length - 1) // length, 1)
        )
        parts.append((first + np.arange(length)).reshape(4000, -1)[:, :n])
    return np.concatenate(parts, axis=1)


def paired(y: A, p: A, base: A, length: int) -> dict[str, float]:
    if y.shape != (22, 8) or p.shape != y.shape or base.shape != y.shape:
        raise ValueError("Expected 22 months and 8 divisions")
    a, b = [(np.log1p(z) - np.log1p(y)) ** 2 for z in [p, base]]

    def score(e: A) -> A:
        return np.sqrt(e.mean(axis=-2)).mean(axis=-1)

    delta = score(a) - score(b)
    sample = score(a[blocks(length)]) - score(b[blocks(length)])
    lo, hi = np.quantile(sample, [0.025, 0.975])
    return {
        "delta": float(delta),
        "lower": float(lo),
        "upper": float(hi),
        "wins": int((a.mean(axis=1) < b.mean(axis=1)).sum()),
    }


def score_contrast(a: A, b: A, length: int) -> dict[str, float]:
    """Keep divisions and models paired within each sampled month."""
    if a.shape != (22, 8) or b.shape != a.shape:
        raise ValueError("Expected a complete panel")
    delta = (a - b).mean(axis=1)
    draws = delta[blocks(length)].mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return {
        "delta": float(delta.mean()),
        "lower": float(lo),
        "upper": float(hi),
        "wins": int((delta < 0).sum()),
    }


def stats(g: pd.DataFrame) -> dict[str, float]:
    sq = (np.log1p(g.point) - np.log1p(g.actual)) ** 2
    return {
        "n": len(g),
        "macro": float(np.sqrt(sq.groupby(g.division).mean()).mean()),
        "mae": float((g.point - g.actual).abs().mean()),
        "total": float(g.point.sum()),
        "observed": float(g.actual.sum()),
        "bias": float(100 * (g.point.sum() / g.actual.sum() - 1)),
    }


def summarize(d: pd.DataFrame, split: str = "") -> pd.DataFrame:
    keys = ["h", "model"] + ([split] if split else [])
    out = []
    for key, g in d.groupby(keys):
        row = {**dict(zip(keys, key, strict=True)), **stats(g)}
        if "wis" in d.columns:
            row.update(
                wis=g.wis.mean(),
                wis_log=g.wis_log.mean(),
                coverage=g.covered.mean(),
                width=g.width.mean(),
                pit_mean=g.pit.mean(),
                mae_median=(g.q50 - g.actual).abs().mean(),
            )
        out.append(row)
    return pd.DataFrame(out)
