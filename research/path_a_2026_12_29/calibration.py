"""Probabilistic predictions, quantile scores and randomized diagnostics."""

import numpy as np
import pandas as pd
from counts import forecast
from design import DIV, HERE, MONTHS, A, Panel, design
from scipy.stats import nbinom

Q = np.array([0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
LABELS = ["q05", "q10", "q25", "q50", "q75", "q90", "q95"]


def wis(y: A, q: A, log: bool = False) -> A:
    """Twice the mean pinball loss, equivalent to WIS for these seven quantiles."""
    if (
        q.shape != (*y.shape, 7)
        or not np.isfinite(q).all()
        or (np.diff(q, axis=-1) < 0).any()
        or (q < 0).any()
    ):
        raise ValueError("Invalid quantiles")
    if log:
        y, q = np.log1p(y), np.log1p(q)
    err = y[..., None] - q
    return 2 * np.mean(np.maximum(Q * err, (Q - 1) * err), axis=-1)


def uniform(t: int, h: int) -> A:
    return np.random.default_rng(29122026 + 100 * h + t).random(8)


def residual_dist(
    y: A,
    p: A,
    t: int,
    h: int,
    pooled: bool = False,
    start: int = 18,
    scaled: bool = False,
) -> tuple[A, A, int]:
    """Signed log residuals. Past realized forecasts only. Jitter ranks for finite ensembles."""
    stop = t - h + 1
    cal = slice(max(start, stop - 12), stop)
    e = np.log1p(y[cal]) - np.log1p(p[cal])
    if not len(e) or not np.isfinite(e).all():
        raise ValueError("No calibration history")
    if scaled:
        # Stabilize division RMS with six pseudo-months at the pooled second moment.
        scales = np.sqrt(((e**2).sum(axis=0) + 6 * np.mean(e**2)) / (len(e) + 6))
        scales = np.maximum(scales, 1e-8)
        e = ((e / scales).reshape(-1, 1)) * scales
    elif pooled:
        e = np.broadcast_to(e.reshape(-1, 1), (e.size, 8))
    samples = np.maximum(0, np.expm1(np.log1p(p[t]) + e))
    q = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
    below = (samples < y[t]).sum(axis=0)
    ties = (samples == y[t]).sum(axis=0)
    rank = (below + uniform(t, h) * (ties + 1)) / (len(samples) + 1)
    return q, rank, len(samples)


def detail(
    model: str, h: int, t: int, y: A, p: A, q: A, u: A, size: float = 0, ncal: int = 0
) -> pd.DataFrame:
    return pd.DataFrame(
        dict(
            h=h,
            model=model,
            month=MONTHS[t],
            division=DIV,
            actual=y,
            point=p,
            size=size,
            ncal=ncal,
            pit=u,
            wis=wis(y, q),
            wis_log=wis(y, q, True),
            covered=(q[:, 1] <= y) & (y <= q[:, 5]),
            width=q[:, 5] - q[:, 1],
            **dict(zip(LABELS, q.T, strict=True)),
        )
    )


def empirical(
    d: Panel,
    p: A,
    h: int,
    name: str,
    pooled: bool = False,
    later: bool = False,
    scaled: bool = False,
) -> pd.DataFrame:
    out = []
    for t in range(33 if later else 24, len(d.y)):
        q, u, n = residual_dist(
            d.y, p, t, h, pooled, start=24 if later else 18, scaled=scaled
        )
        out.append(
            detail(
                ("scaled_" if scaled else ("pool_" if pooled else "local_")) + name,
                h,
                t,
                d.y[t],
                p[t],
                q,
                u,
                ncal=n,
            )
        )
    return pd.concat(out, ignore_index=True)


def offset_population(origin: str) -> A:
    filename = "preliminary.csv" if origin < "2023-11" else "population.csv"
    people = (
        pd.read_csv(HERE / "inputs" / filename)
        .set_index("division")
        .loc[list(DIV), "population"]
        .to_numpy(float)
    )
    if people.sum() != 165158616:
        raise ValueError("Population check failed")
    return people


def nb(d: Panel, h: int, name: str) -> pd.DataFrame:
    x, start, _ = design(d, name, h)
    out = []
    for t in range(24, len(d.y)):
        people = offset_population(MONTHS[t - h])
        train = slice(start, t - h + 1)
        mu, k, _ = forecast(x[train], d.y[train], x[t], people)
        dist = nbinom(k, k / (k + mu))
        q = np.asarray(dist.ppf(Q[:, None]), float).T
        u = np.asarray(dist.cdf(d.y[t] - 1) + uniform(t, h) * dist.pmf(d.y[t]), float)
        out.append(detail("nb_" + name, h, t, d.y[t], mu, q, u, size=k))
    return pd.concat(out, ignore_index=True)
