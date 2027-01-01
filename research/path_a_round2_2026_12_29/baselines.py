"""Fair origin-available simple forecasting baselines across leads and periods."""

from __future__ import annotations

import numpy as np
import pandas as pd
from comparison2 import TIE_TOL
from holdout_2026 import MONTHS_EXT, _blocks_11
from numpy.typing import NDArray
from previous import A, Q, wis

BASELINE_NAMES = (
    "persistence",
    "seasonal_naive",
    "climatology_log",
    "climatology_mean",
)


def _sample_blocks(
    rng: np.random.Generator,
    n_months: int,
    length: int,
    draws: int,
) -> NDArray[np.int64]:
    k = (n_months + length - 1) // length
    starts = rng.integers(0, n_months - length + 1, (draws, k, 1))
    return (starts + np.arange(length)).reshape(draws, -1)[:, :n_months]


def persistence(y: A, h: int) -> A:
    """Origin-value persistence: predict y[t - h] for target month t."""
    point = np.full_like(y, np.nan, dtype=float)
    point[h:] = y[:-h]
    return point


def seasonal_naive(y: A, h: int) -> A:
    """Seasonal-naive baseline: predict y[t - 12] (strictly <= t - h for h < 12)."""
    if h >= 12:
        raise ValueError("Seasonal-naive requires h < 12 to remain origin-available")
    point = np.full_like(y, np.nan, dtype=float)
    point[12:] = y[:-12]
    return point


def climatology_log(y: A, h: int) -> A:
    """Expanding same-calendar-month geometric mean using strictly prior observations <= t - h."""
    point = np.full_like(y, np.nan, dtype=float)
    z = np.log1p(y)
    for t in range(12, len(y)):
        prior = [s for s in range(t % 12, t - h + 1, 12)]
        if prior:
            point[t] = np.expm1(z[prior].mean(axis=0))
    return point


def climatology_mean(y: A, h: int) -> A:
    """Expanding same-calendar-month arithmetic mean using strictly prior observations <= t - h."""
    point = np.full_like(y, np.nan, dtype=float)
    for t in range(12, len(y)):
        prior = [s for s in range(t % 12, t - h + 1, 12)]
        if prior:
            point[t] = y[prior].mean(axis=0)
    return point


def build_baseline_predictions(y: A, h: int) -> dict[str, A]:
    """Return all simple origin-available baseline predictions for lead h."""
    return {
        "persistence": persistence(y, h),
        "seasonal_naive": seasonal_naive(y, h),
        "climatology_log": climatology_log(y, h),
        "climatology_mean": climatology_mean(y, h),
    }


def _centered_residual_scores(
    y: A,
    p: A,
    h: int,
    target_indices: list[int],
    min_cal_idx: int = 18,
) -> tuple[A, A, A, A]:
    """Apply the identical median-centered scaled-residual construction used for ridge."""
    n_t = len(target_indices)
    wis_count = np.empty((n_t, y.shape[1]), dtype=float)
    wis_log = np.empty((n_t, y.shape[1]), dtype=float)
    cov = np.empty((n_t, y.shape[1]), dtype=float)
    wid = np.empty((n_t, y.shape[1]), dtype=float)
    for row_i, t in enumerate(target_indices):
        stop = t - h + 1
        cal = slice(max(min_cal_idx, stop - 12), stop)
        e = np.log1p(y[cal]) - np.log1p(p[cal])
        if np.isnan(e).any():
            raise ValueError(f"NaN residual in calibration window for t={t}, h={h}")
        scales = np.sqrt(((e**2).sum(axis=0) + 6 * np.mean(e**2)) / (len(e) + 6))
        scales = np.maximum(scales, 1e-8)
        normalized = (e / scales).ravel()
        shift = np.quantile(normalized, 0.5, method="inverted_cdf")
        e_adj = (normalized[:, None] - shift) * scales
        samples = np.maximum(0.0, np.expm1(np.log1p(p[t]) + e_adj))
        samples = np.where(np.abs(e_adj) <= TIE_TOL, p[t], samples)
        q = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
        wis_count[row_i] = wis(y[t], q, log=False)
        wis_log[row_i] = wis(y[t], q, log=True)
        cov[row_i] = ((q[:, 1] <= y[t]) & (y[t] <= q[:, 5])).astype(float)
        wid[row_i] = q[:, 5] - q[:, 1]
    return wis_count, wis_log, cov, wid


def evaluate_simple_baselines(
    y: A,
    fixed_preds: dict[tuple[str, int], A],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Score simple baselines alongside fixed ridge history and suitability across periods."""
    periods = [
        (
            "dev_2024_2025",
            [i for i, m in enumerate(MONTHS_EXT) if "2024-01" <= m <= "2025-10"],
            29122026,
        ),
        (
            "jan_nov_2026",
            [i for i, m in enumerate(MONTHS_EXT) if "2026-01" <= m <= "2026-11"],
            30122026,
        ),
    ]

    summary_rows: list[dict[str, object]] = []
    paired_rows: list[dict[str, object]] = []

    for period, target_idx, seed in periods:
        y_sub = y[target_idx]
        obs_total = float(y_sub.sum())
        if period == "dev_2024_2025":
            rng = np.random.default_rng(seed)
            idx_blocks = np.concatenate(
                [
                    _sample_blocks(rng, 12, 3, 4000),
                    _sample_blocks(rng, 10, 3, 4000) + 12,
                ],
                axis=1,
            )
        else:
            idx_blocks = _blocks_11(3)

        for h in (1, 2, 3):
            preds = build_baseline_predictions(y, h)
            preds["ridge_history"] = fixed_preds[("history", h)]
            preds["ridge_suitability"] = fixed_preds[("index", h)]

            per_model_sq: dict[str, A] = {}
            per_model_wis: dict[str, A] = {}
            per_model_wis_log: dict[str, A] = {}

            for model_name in (*BASELINE_NAMES, "ridge_history", "ridge_suitability"):
                p_all = preds[model_name]
                p_sub = p_all[target_idx]
                if np.isnan(p_sub).any():
                    raise ValueError(f"NaN prediction for {model_name} at h={h}")
                sq = (np.log1p(p_sub) - np.log1p(y_sub)) ** 2
                w_c, w_l, cov, wid = _centered_residual_scores(y, p_all, h, target_idx)
                per_model_sq[model_name] = sq
                per_model_wis[model_name] = w_c
                per_model_wis_log[model_name] = w_l

                pred_total = float(p_sub.sum())
                summary_rows.append(
                    {
                        "window": period,
                        "h": h,
                        "model": model_name,
                        "n": int(y_sub.size),
                        "log_rmse": float(np.sqrt(sq.mean(axis=0)).mean()),
                        "mae": float(np.abs(p_sub - y_sub).mean()),
                        "total": pred_total,
                        "observed": obs_total,
                        "bias": float(100.0 * (pred_total / obs_total - 1.0)),
                        "wis": float(w_c.mean()),
                        "wis_log": float(w_l.mean()),
                        "coverage": float(cov.mean()),
                        "width": float(wid.mean()),
                    }
                )

            # Paired contrasts: ridge_history minus each simple baseline (negative favors ridge_history).
            ea_h = per_model_sq["ridge_history"]
            wa_h = per_model_wis["ridge_history"]
            la_h = per_model_wis_log["ridge_history"]
            for base_name in BASELINE_NAMES:
                eb = per_model_sq[base_name]
                wb = per_model_wis[base_name]
                lb = per_model_wis_log[base_name]

                delta_rmse = float(
                    np.sqrt(ea_h.mean(axis=0)).mean() - np.sqrt(eb.mean(axis=0)).mean()
                )
                draws_rmse = np.sqrt(ea_h[idx_blocks].mean(axis=1)).mean(
                    axis=1
                ) - np.sqrt(eb[idx_blocks].mean(axis=1)).mean(axis=1)
                lo_r, hi_r = np.quantile(draws_rmse, [0.025, 0.975])
                paired_rows.append(
                    {
                        "window": period,
                        "h": h,
                        "comparison": f"ridge_history_vs_{base_name}",
                        "metric": "log_rmse",
                        "length": 3,
                        "delta": delta_rmse,
                        "lower": float(lo_r),
                        "upper": float(hi_r),
                        "wins": int((ea_h.mean(axis=1) < eb.mean(axis=1)).sum()),
                    }
                )

                for metric_name, arr_a, arr_b in (
                    ("wis", wa_h, wb),
                    ("wis_log", la_h, lb),
                ):
                    month_diff = (arr_a - arr_b).mean(axis=1)
                    draws = month_diff[idx_blocks].mean(axis=1)
                    lo_w, hi_w = np.quantile(draws, [0.025, 0.975])
                    paired_rows.append(
                        {
                            "window": period,
                            "h": h,
                            "comparison": f"ridge_history_vs_{base_name}",
                            "metric": metric_name,
                            "length": 3,
                            "delta": float(month_diff.mean()),
                            "lower": float(lo_w),
                            "upper": float(hi_w),
                            "wins": int((month_diff < 0.0).sum()),
                        }
                    )

    return pd.DataFrame(summary_rows), pd.DataFrame(paired_rows)
