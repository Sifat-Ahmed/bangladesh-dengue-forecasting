"""Targeted calibration, matched-window, and division diagnostics."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from baselines import evaluate_simple_baselines
from comparison2 import TIE_TOL
from holdout_2026 import MONTHS_EXT, _blocks_11, _fixed, load_extended
from numpy.typing import NDArray
from previous import DIV, HERE, A, Q, T, wis

NEW = HERE / "tables"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _macro_log_rmse(actual: A, pred: A) -> float:
    sq = (np.log1p(pred) - np.log1p(actual)) ** 2
    return float(np.sqrt(sq.mean(axis=0)).mean())


def _sample_blocks(
    rng: np.random.Generator,
    n_months: int,
    length: int,
    draws: int,
    circular: bool = False,
) -> NDArray[np.int64]:
    k = (n_months + length - 1) // length
    if circular:
        starts = rng.integers(0, n_months, (draws, k, 1))
        return ((starts + np.arange(length)) % n_months).reshape(draws, -1)[
            :, :n_months
        ]
    starts = rng.integers(0, n_months - length + 1, (draws, k, 1))
    return (starts + np.arange(length)).reshape(draws, -1)[:, :n_months]


def _matched_windows_and_contrasts(
    dev_pts: pd.DataFrame, ext_pts: pd.DataFrame, y_all: A
) -> pd.DataFrame:
    """Compute matched Jan-Oct windows, full-year totals, index-vs-aux, and between-period shifts."""
    all_pts = pd.concat(
        [
            dev_pts[["h", "model", "month", "division", "actual", "point"]],
            ext_pts[["h", "model", "month", "division", "actual", "point"]],
        ],
        ignore_index=True,
    )
    rows: list[dict[str, object]] = []

    # 1. Matched Jan-Oct calendar windows across 2024, 2025, 2026 + full-year 2024 & 2025.
    win_defs = [
        ("jan_oct_2024", "2024-01", "2024-10"),
        ("jan_oct_2025", "2025-01", "2025-10"),
        ("jan_oct_2026", "2026-01", "2026-10"),
        ("full_2024", "2024-01", "2024-12"),
        ("full_2025", "2025-01", "2025-12"),
        ("dev_2024_2025", "2024-01", "2025-10"),
        ("jan_nov_2026", "2026-01", "2026-11"),
    ]
    for wname, start, end in win_defs:
        sub = all_pts[(all_pts.month >= start) & (all_pts.month <= end)]
        m_idx = [i for i, m in enumerate(MONTHS_EXT) if start <= m <= end]
        obs_total = float(y_all[m_idx].sum())
        for h in (1, 2, 3):
            sh = sub[sub.h == h]
            p_hist = (
                sh[sh.model == "history"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            p_idx = (
                sh[sh.model == "index"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            p_aux = (
                sh[sh.model == "aux"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            act = (
                sh[sh.model == "history"]
                .pivot(index="month", columns="division", values="actual")[list(DIV)]
                .to_numpy(float)
            )
            rows.append(
                {
                    "section": "matched_window",
                    "window": wname,
                    "h": h,
                    "length": 0,
                    "admissions": obs_total,
                    "history_rmse": _macro_log_rmse(act, p_hist),
                    "index_rmse": _macro_log_rmse(act, p_idx),
                    "aux_rmse": _macro_log_rmse(act, p_aux),
                    "delta_index_history": _macro_log_rmse(act, p_idx)
                    - _macro_log_rmse(act, p_hist),
                    "delta_index_aux": _macro_log_rmse(act, p_idx)
                    - _macro_log_rmse(act, p_aux),
                    "lower": np.nan,
                    "upper": np.nan,
                }
            )

    # 2. Direct index-vs-aux contrast in development (2024-2025) and 2026 (3m blocks).
    for period, start, end, seed in [
        ("dev_2024_2025", "2024-01", "2025-10", 29122026),
        ("jan_nov_2026", "2026-01", "2026-11", 30122026),
    ]:
        sub = all_pts[(all_pts.month >= start) & (all_pts.month <= end)]
        for h in (1, 2, 3):
            sh = sub[sub.h == h]
            p_idx = (
                sh[sh.model == "index"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            p_aux = (
                sh[sh.model == "aux"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            act = (
                sh[sh.model == "index"]
                .pivot(index="month", columns="division", values="actual")[list(DIV)]
                .to_numpy(float)
            )
            ea = (np.log1p(p_idx) - np.log1p(act)) ** 2
            eb = (np.log1p(p_aux) - np.log1p(act)) ** 2
            delta = float(
                np.sqrt(ea.mean(axis=0)).mean() - np.sqrt(eb.mean(axis=0)).mean()
            )
            rng = np.random.default_rng(seed)
            if period == "dev_2024_2025":
                i24 = _sample_blocks(rng, 12, 3, 4000)
                i25 = _sample_blocks(rng, 10, 3, 4000) + 12
                idx = np.concatenate([i24, i25], axis=1)
            else:
                idx = _blocks_11(3)
            draws = np.sqrt(ea[idx].mean(axis=1)).mean(axis=1) - np.sqrt(
                eb[idx].mean(axis=1)
            ).mean(axis=1)
            lo, hi = np.quantile(draws, [0.025, 0.975])
            rows.append(
                {
                    "section": "index_vs_aux",
                    "window": period,
                    "h": h,
                    "length": 3,
                    "admissions": float(act.sum()),
                    "history_rmse": np.nan,
                    "index_rmse": float(np.sqrt(ea.mean(axis=0)).mean()),
                    "aux_rmse": float(np.sqrt(eb.mean(axis=0)).mean()),
                    "delta_index_history": np.nan,
                    "delta_index_aux": delta,
                    "lower": float(lo),
                    "upper": float(hi),
                }
            )

    # 3. Between-period change in weather contrast: (2026 delta) - (Dev delta).
    for h in (1, 2, 3):
        sh_dev = all_pts[
            (all_pts.h == h)
            & (all_pts.month >= "2024-01")
            & (all_pts.month <= "2025-10")
        ]
        sh_26 = all_pts[(all_pts.h == h) & (all_pts.month >= "2026-01")]
        a_dev = (
            sh_dev[sh_dev.model == "index"]
            .pivot(index="month", columns="division", values="point")[list(DIV)]
            .to_numpy(float)
        )
        b_dev = (
            sh_dev[sh_dev.model == "history"]
            .pivot(index="month", columns="division", values="point")[list(DIV)]
            .to_numpy(float)
        )
        y_dev = (
            sh_dev[sh_dev.model == "history"]
            .pivot(index="month", columns="division", values="actual")[list(DIV)]
            .to_numpy(float)
        )
        a_26 = (
            sh_26[sh_26.model == "index"]
            .pivot(index="month", columns="division", values="point")[list(DIV)]
            .to_numpy(float)
        )
        b_26 = (
            sh_26[sh_26.model == "history"]
            .pivot(index="month", columns="division", values="point")[list(DIV)]
            .to_numpy(float)
        )
        y_26 = (
            sh_26[sh_26.model == "history"]
            .pivot(index="month", columns="division", values="actual")[list(DIV)]
            .to_numpy(float)
        )
        ea_d = (np.log1p(a_dev) - np.log1p(y_dev)) ** 2
        eb_d = (np.log1p(b_dev) - np.log1p(y_dev)) ** 2
        ea_26 = (np.log1p(a_26) - np.log1p(y_26)) ** 2
        eb_26 = (np.log1p(b_26) - np.log1p(y_26)) ** 2
        diff_obs = float(
            np.sqrt(ea_26.mean(axis=0)).mean() - np.sqrt(eb_26.mean(axis=0)).mean()
        ) - float(np.sqrt(ea_d.mean(axis=0)).mean() - np.sqrt(eb_d.mean(axis=0)).mean())
        for length in (2, 3, 6):
            rng = np.random.default_rng(791)
            i24 = _sample_blocks(rng, 12, length, 20000)
            i25 = _sample_blocks(rng, 10, length, 20000) + 12
            i_dev = np.concatenate([i24, i25], axis=1)
            i_26 = _sample_blocks(rng, 11, length, 20000)
            d_dev = np.sqrt(ea_d[i_dev].mean(axis=1)).mean(axis=1) - np.sqrt(
                eb_d[i_dev].mean(axis=1)
            ).mean(axis=1)
            d_26 = np.sqrt(ea_26[i_26].mean(axis=1)).mean(axis=1) - np.sqrt(
                eb_26[i_26].mean(axis=1)
            ).mean(axis=1)
            lo, hi = np.quantile(d_26 - d_dev, [0.025, 0.975])
            rows.append(
                {
                    "section": "between_period_change",
                    "window": "2026_minus_dev",
                    "h": h,
                    "length": length,
                    "admissions": np.nan,
                    "history_rmse": np.nan,
                    "index_rmse": np.nan,
                    "aux_rmse": np.nan,
                    "delta_index_history": diff_obs,
                    "delta_index_aux": np.nan,
                    "lower": float(lo),
                    "upper": float(hi),
                }
            )
    return pd.DataFrame(rows)


def _ridge_residual_eval(
    y: A,
    p: A,
    h: int,
    target_indices: list[int],
    center: bool,
    min_cal_idx: int,
) -> dict[str, float]:
    """Evaluate ridge empirical intervals over target_indices with configurable cal start."""
    wis_vals: list[float] = []
    cov_vals: list[float] = []
    wid_vals: list[float] = []
    ncal_vals: list[int] = []
    for t in target_indices:
        stop = t - h + 1
        cal = slice(max(min_cal_idx, stop - 12), stop)
        e = np.log1p(y[cal]) - np.log1p(p[cal])
        scales = np.sqrt(((e**2).sum(axis=0) + 6 * np.mean(e**2)) / (len(e) + 6))
        scales = np.maximum(scales, 1e-8)
        normalized = (e / scales).ravel()
        if center:
            shift = np.quantile(normalized, 0.5, method="inverted_cdf")
            e_adj = (normalized[:, None] - shift) * scales
        else:
            e_adj = normalized[:, None] * scales
        samples = np.maximum(0.0, np.expm1(np.log1p(p[t]) + e_adj))
        if center:
            samples = np.where(np.abs(e_adj) <= TIE_TOL, p[t], samples)
        q = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
        wis_vals.extend(wis(y[t], q, log=False).tolist())
        cov_vals.extend(((q[:, 1] <= y[t]) & (y[t] <= q[:, 5])).astype(float).tolist())
        wid_vals.extend((q[:, 5] - q[:, 1]).tolist())
        ncal_vals.append(len(e))
    return {
        "wis": float(np.mean(wis_vals)),
        "coverage": float(np.mean(cov_vals)),
        "width": float(np.mean(wid_vals)),
        "min_ncal_months": float(min(ncal_vals)),
        "max_ncal_months": float(max(ncal_vals)),
    }


def _calibration_mechanism(
    y: A,
    fixed_preds: dict[tuple[str, int], A],
    dev_dist: pd.DataFrame,
    ext_dist: pd.DataFrame,
) -> pd.DataFrame:
    """Compare ridge with/without 2023 residuals on matched dates against fixed NB2."""
    rows: list[dict[str, object]] = []

    # A. Same-target Oct 2024 - Oct 2025 comparison with (min_cal=18) vs without 2023 (min_cal=24).
    oct24_oct25 = [i for i, m in enumerate(MONTHS_EXT) if "2024-10" <= m <= "2025-10"]
    for h in (1, 2, 3):
        for base in ("history", "index"):
            p = fixed_preds[(base, h)]
            for center, label in ((False, "scaled"), (True, "centered")):
                for min_cal, rule in ((18, "with_2023"), (24, "excl_2023")):
                    stats = _ridge_residual_eval(y, p, h, oct24_oct25, center, min_cal)
                    rows.append(
                        {
                            "window": "oct24_oct25",
                            "h": h,
                            "model": f"{label}_{base}",
                            "rule": rule,
                            **stats,
                        }
                    )
        for nb_mod in (
            "rate_cv_history",
            "rate_cv_index",
            "rate1_history",
            "rate1_index",
        ):
            sub = dev_dist[
                (dev_dist.h == h)
                & (dev_dist.model == nb_mod)
                & (dev_dist.month >= "2024-10")
                & (dev_dist.month <= "2025-10")
            ]
            rows.append(
                {
                    "window": "oct24_oct25",
                    "h": h,
                    "model": f"nb_{nb_mod}",
                    "rule": "nb2",
                    "wis": float(sub.wis.mean()),
                    "coverage": float(
                        ((sub.q10 <= sub.actual) & (sub.actual <= sub.q90)).mean()
                    ),
                    "width": float((sub.q90 - sub.q10).mean()),
                    "min_ncal_months": np.nan,
                    "max_ncal_months": np.nan,
                }
            )

    # B. Multi-window summary: Jan 2024-Oct 2025, Mar-Oct 2025 (all leads free of 2023), Jan-Nov 2026.
    dev_sub = dev_dist.copy()
    dev_sub["model"] = dev_sub["model"].replace(
        {
            "rate_cv_history": "nb_rate_cv_history",
            "rate_cv_index": "nb_rate_cv_index",
            "rate1_history": "nb_rate1_history",
            "rate1_index": "nb_rate1_index",
        }
    )
    all_dist = pd.concat(
        [
            dev_sub[["h", "model", "month", "division", "actual", "q10", "q90", "wis"]],
            ext_dist[
                ["h", "model", "month", "division", "actual", "q10", "q90", "wis"]
            ],
        ],
        ignore_index=True,
    )
    for wname, start, end in [
        ("jan24_oct25", "2024-01", "2025-10"),
        ("mar25_oct25", "2025-03", "2025-10"),
        ("jan26_nov26", "2026-01", "2026-11"),
    ]:
        sub = all_dist[(all_dist.month >= start) & (all_dist.month <= end)]
        for h in (1, 2, 3):
            for mod in (
                "scaled_history",
                "scaled_index",
                "centered_history",
                "centered_index",
                "nb_rate_cv_history",
                "nb_rate_cv_index",
                "nb_rate1_history",
                "nb_rate1_index",
            ):
                g = sub[(sub.h == h) & (sub.model == mod)]
                rows.append(
                    {
                        "window": wname,
                        "h": h,
                        "model": mod,
                        "rule": "standard",
                        "wis": float(g.wis.mean()),
                        "coverage": float(
                            ((g.q10 <= g.actual) & (g.actual <= g.q90)).mean()
                        ),
                        "width": float((g.q90 - g.q10).mean()),
                        "min_ncal_months": np.nan,
                        "max_ncal_months": np.nan,
                    }
                )
    return pd.DataFrame(rows)


def _calibration_monthly_2026(ext_dist: pd.DataFrame) -> pd.DataFrame:
    """Decompose 1-month 2026 centered vs uncentered ridge WIS by month."""
    d1 = ext_dist[(ext_dist.h == 1) & (ext_dist.month >= "2026-01")].copy()
    months = sorted(d1.month.unique())
    rows: list[dict[str, object]] = []
    diffs: list[float] = []
    for m in months:
        sub = d1[d1.month == m]
        vals: dict[str, float] = {}
        med_pen: dict[str, float] = {}
        wid: dict[str, float] = {}
        for mod in (
            "centered_index",
            "centered_history",
            "scaled_index",
            "scaled_history",
        ):
            g = sub[sub.model == mod]
            vals[mod] = float(g.wis.mean())
            med_pen[mod] = float((g.q50 - g.actual).abs().mean())
            wid[mod] = float(g.width.mean())
        wc_cent = vals["centered_index"] - vals["centered_history"]
        wc_uncent = vals["scaled_index"] - vals["scaled_history"]
        dod = wc_cent - wc_uncent
        diffs.append(dod)
        rows.append(
            {
                "month": m,
                "wis_centered_index": vals["centered_index"],
                "wis_centered_history": vals["centered_history"],
                "wis_scaled_index": vals["scaled_index"],
                "wis_scaled_history": vals["scaled_history"],
                "weather_change_centered": wc_cent,
                "weather_change_uncentered": wc_uncent,
                "difference_of_changes": dod,
                "median_mae_centered_index": med_pen["centered_index"],
                "median_mae_scaled_index": med_pen["scaled_index"],
                "width80_centered_index": wid["centered_index"],
                "width80_scaled_index": wid["scaled_index"],
                "dod_lower_3m": np.nan,
                "dod_upper_3m": np.nan,
            }
        )
    arr = np.asarray(diffs, float)
    draws = arr[_blocks_11(3)].mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975])
    mean_row = {
        "month": "MEAN_2026",
        "wis_centered_index": float(np.mean([r["wis_centered_index"] for r in rows])),
        "wis_centered_history": float(
            np.mean([r["wis_centered_history"] for r in rows])
        ),
        "wis_scaled_index": float(np.mean([r["wis_scaled_index"] for r in rows])),
        "wis_scaled_history": float(np.mean([r["wis_scaled_history"] for r in rows])),
        "weather_change_centered": float(
            np.mean([r["weather_change_centered"] for r in rows])
        ),
        "weather_change_uncentered": float(
            np.mean([r["weather_change_uncentered"] for r in rows])
        ),
        "difference_of_changes": float(arr.mean()),
        "median_mae_centered_index": float(
            np.mean([r["median_mae_centered_index"] for r in rows])
        ),
        "median_mae_scaled_index": float(
            np.mean([r["median_mae_scaled_index"] for r in rows])
        ),
        "width80_centered_index": float(
            np.mean([r["width80_centered_index"] for r in rows])
        ),
        "width80_scaled_index": float(
            np.mean([r["width80_scaled_index"] for r in rows])
        ),
        "dod_lower_3m": float(lo),
        "dod_upper_3m": float(hi),
    }
    rows.append(mean_row)
    return pd.DataFrame(rows)


def _wis_components_and_sensitivity_2026(
    ext_dist: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Decompose 1-month 2026 ridge count WIS into components and leave-one-unit checks."""
    d1 = ext_dist[(ext_dist.h == 1) & (ext_dist.month >= "2026-01")].copy()
    models = (
        "centered_history",
        "centered_index",
        "scaled_history",
        "scaled_index",
    )

    def _decompose(df: pd.DataFrame) -> dict[str, float]:
        y = df["actual"].to_numpy(float)
        med = np.abs(y - df["q50"].to_numpy(float)) / 7.0
        wid = np.zeros_like(y)
        over = np.zeros_like(y)
        under = np.zeros_like(y)
        # 50%, 80%, 90% central intervals with alphas 0.50, 0.20, 0.10.
        for lo_c, hi_c, alpha in (
            ("q25", "q75", 0.50),
            ("q10", "q90", 0.20),
            ("q05", "q95", 0.10),
        ):
            lo = df[lo_c].to_numpy(float)
            hi = df[hi_c].to_numpy(float)
            wid += (alpha / 7.0) * (hi - lo)
            over += (2.0 / 7.0) * np.maximum(lo - y, 0.0)
            under += (2.0 / 7.0) * np.maximum(y - hi, 0.0)
        return {
            "median_term": float(med.mean()),
            "width_term": float(wid.mean()),
            "overforecast": float(over.mean()),
            "underforecast": float(under.mean()),
            "wis": float(df["wis"].mean()),
            "wis_log": float(df["wis_log"].mean()),
        }

    comp_map: dict[str, dict[str, float]] = {
        m: _decompose(d1[d1.model == m]) for m in models
    }
    months = sorted(d1.month.unique())
    m_mat: dict[str, NDArray[np.float64]] = {
        m: np.asarray(
            [
                float(d1[(d1.model == m) & (d1.month == mo)]["wis"].mean())
                for mo in months
            ],
            float,
        )
        for m in models
    }
    idx3 = _blocks_11(3)
    uncent_m = m_mat["scaled_index"] - m_mat["scaled_history"]
    cent_m = m_mat["centered_index"] - m_mat["centered_history"]
    diff_m = cent_m - uncent_m
    ranges = {
        "scaled_delta": tuple(
            float(v) for v in np.quantile(uncent_m[idx3].mean(axis=1), [0.025, 0.975])
        ),
        "centered_delta": tuple(
            float(v) for v in np.quantile(cent_m[idx3].mean(axis=1), [0.025, 0.975])
        ),
        "difference": tuple(
            float(v) for v in np.quantile(diff_m[idx3].mean(axis=1), [0.025, 0.975])
        ),
    }

    cols = (
        "median_term",
        "width_term",
        "overforecast",
        "underforecast",
        "wis",
        "wis_log",
    )
    comp_map["scaled_delta"] = {
        c: comp_map["scaled_index"][c] - comp_map["scaled_history"][c] for c in cols
    }
    comp_map["centered_delta"] = {
        c: comp_map["centered_index"][c] - comp_map["centered_history"][c] for c in cols
    }
    comp_map["difference"] = {
        c: comp_map["centered_delta"][c] - comp_map["scaled_delta"][c] for c in cols
    }

    comp_rows: list[dict[str, object]] = []
    for key in (
        "centered_history",
        "centered_index",
        "scaled_history",
        "scaled_index",
        "scaled_delta",
        "centered_delta",
        "difference",
    ):
        lo, hi = ranges.get(key, (np.nan, np.nan))
        comp_rows.append(
            {"model": key, **comp_map[key], "lower_3m": lo, "upper_3m": hi}
        )

    # Leave-one-month-out and leave-one-division-out sensitivity checks.
    sens_rows: list[dict[str, object]] = []
    for unit_col, label, values in (
        ("month", "month", months),
        ("division", "division", list(DIV)),
    ):
        for omitted in values:
            sub = d1[d1[unit_col] != omitted]
            u_d = float(sub[sub.model == "scaled_index"]["wis"].mean()) - float(
                sub[sub.model == "scaled_history"]["wis"].mean()
            )
            c_d = float(sub[sub.model == "centered_index"]["wis"].mean()) - float(
                sub[sub.model == "centered_history"]["wis"].mean()
            )
            sens_rows.append(
                {
                    "excluded_unit": label,
                    "omitted": omitted,
                    "uncentered_delta": u_d,
                    "centered_delta": c_d,
                    "difference": c_d - u_d,
                }
            )
    return pd.DataFrame(comp_rows), pd.DataFrame(sens_rows)


def _centering_all_leads(
    dev_dist: pd.DataFrame, ext_dist: pd.DataFrame
) -> pd.DataFrame:
    """Compare uncentered vs centered ridge count/log WIS across all leads and windows."""
    all_dist = pd.concat(
        [
            dev_dist[["h", "model", "month", "division", "wis", "wis_log"]],
            ext_dist[["h", "model", "month", "division", "wis", "wis_log"]],
        ],
        ignore_index=True,
    )
    windows = [
        ("dev_2024_2025", "2024-01", "2025-10"),
        ("jan_nov_2026", "2026-01", "2026-11"),
        ("jan_aug_2026", "2026-01", "2026-08"),
        ("sep_nov_2026", "2026-09", "2026-11"),
        ("nov25_nov26", "2025-11", "2026-11"),
    ]
    rows: list[dict[str, object]] = []
    for wname, start, end in windows:
        sub = all_dist[(all_dist.month >= start) & (all_dist.month <= end)]
        n_months = int(sub["month"].nunique())
        for h in (1, 2, 3):
            g = sub[sub.h == h]
            su = float(g[g.model == "scaled_index"]["wis"].mean()) - float(
                g[g.model == "scaled_history"]["wis"].mean()
            )
            sc = float(g[g.model == "centered_index"]["wis"].mean()) - float(
                g[g.model == "centered_history"]["wis"].mean()
            )
            lu = float(g[g.model == "scaled_index"]["wis_log"].mean()) - float(
                g[g.model == "scaled_history"]["wis_log"].mean()
            )
            lc = float(g[g.model == "centered_index"]["wis_log"].mean()) - float(
                g[g.model == "centered_history"]["wis_log"].mean()
            )
            rows.append(
                {
                    "window": wname,
                    "start": start,
                    "end": end,
                    "h": h,
                    "months": n_months,
                    "uncentered": su,
                    "centered": sc,
                    "change": sc - su,
                    "uncentered_log": lu,
                    "centered_log": lc,
                }
            )
    return pd.DataFrame(rows)


def _residual_windows_2026(y: A, fixed_preds: dict[tuple[str, int], A]) -> pd.DataFrame:
    """Evaluate 1-month 2026 ridge WIS reversal across 10 residual window lengths (6-24m)."""
    targets = [i for i, m in enumerate(MONTHS_EXT) if "2026-01" <= m <= "2026-11"]
    p_hist = fixed_preds[("history", 1)]
    p_idx = fixed_preds[("index", 1)]
    rows: list[dict[str, object]] = []
    for win_len in (6, 9, 10, 11, 12, 13, 14, 15, 18, 24):
        scores: dict[tuple[str, bool], list[float]] = {
            (m, c): [] for m in ("history", "index") for c in (False, True)
        }
        for t in targets:
            stop = t  # h = 1 -> t - h + 1 = t
            cal = slice(max(18, stop - win_len), stop)
            for name, p in (("history", p_hist), ("index", p_idx)):
                e = np.log1p(y[cal]) - np.log1p(p[cal])
                scales = np.sqrt(
                    ((e**2).sum(axis=0) + 6 * np.mean(e**2)) / (len(e) + 6)
                )
                scales = np.maximum(scales, 1e-8)
                normalized = (e / scales).ravel()
                for center in (False, True):
                    if center:
                        shift = np.quantile(normalized, 0.5, method="inverted_cdf")
                        e_adj = (normalized[:, None] - shift) * scales
                    else:
                        e_adj = normalized[:, None] * scales
                    samples = np.maximum(0.0, np.expm1(np.log1p(p[t]) + e_adj))
                    if center:
                        samples = np.where(np.abs(e_adj) <= TIE_TOL, p[t], samples)
                    q = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
                    scores[(name, center)].extend(wis(y[t], q, log=False).tolist())
        uncent = float(np.mean(scores[("index", False)])) - float(
            np.mean(scores[("history", False)])
        )
        cent = float(np.mean(scores[("index", True)])) - float(
            np.mean(scores[("history", True)])
        )
        rows.append(
            {
                "residual_window_months": win_len,
                "uncentered": uncent,
                "centered": cent,
                "shift": cent - uncent,
            }
        )
    return pd.DataFrame(rows)


def _resampling_sensitivity(
    dev_pts: pd.DataFrame, ext_pts: pd.DataFrame, ext_dist: pd.DataFrame
) -> pd.DataFrame:
    """Compute circular block sensitivity, exact 6561/14641 WIS draws, and index vs imputed."""
    all_pts = pd.concat(
        [
            dev_pts[["h", "model", "month", "division", "actual", "point"]],
            ext_pts[["h", "model", "month", "division", "actual", "point"]],
        ],
        ignore_index=True,
    )
    rows: list[dict[str, object]] = []

    # 1. Circular vs non-wrapping between-period shifts (leads 1-3, lengths 3 and 6).
    for h in (1, 2, 3):
        sh_dev = all_pts[
            (all_pts.h == h)
            & (all_pts.month >= "2024-01")
            & (all_pts.month <= "2025-10")
        ]
        sh_26 = all_pts[(all_pts.h == h) & (all_pts.month >= "2026-01")]

        def _sq(frame: pd.DataFrame, mod: str) -> A:
            p = (
                frame[frame.model == mod]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            y = (
                frame[frame.model == mod]
                .pivot(index="month", columns="division", values="actual")[list(DIV)]
                .to_numpy(float)
            )
            return (np.log1p(p) - np.log1p(y)) ** 2

        ea_d, eb_d = _sq(sh_dev, "index"), _sq(sh_dev, "history")
        ea_26, eb_26 = _sq(sh_26, "index"), _sq(sh_26, "history")
        obs = float(
            np.sqrt(ea_26.mean(axis=0)).mean() - np.sqrt(eb_26.mean(axis=0)).mean()
        ) - float(np.sqrt(ea_d.mean(axis=0)).mean() - np.sqrt(eb_d.mean(axis=0)).mean())
        for length in (3, 6):
            for circular in (False, True):
                rng = np.random.default_rng(791)
                i24 = _sample_blocks(rng, 12, length, 20000, circular=circular)
                i25 = _sample_blocks(rng, 10, length, 20000, circular=circular) + 12
                i_dev = np.concatenate([i24, i25], axis=1)
                i_26 = _sample_blocks(rng, 11, length, 20000, circular=circular)
                d_dev = np.sqrt(ea_d[i_dev].mean(axis=1)).mean(axis=1) - np.sqrt(
                    eb_d[i_dev].mean(axis=1)
                ).mean(axis=1)
                d_26 = np.sqrt(ea_26[i_26].mean(axis=1)).mean(axis=1) - np.sqrt(
                    eb_26[i_26].mean(axis=1)
                ).mean(axis=1)
                diffs = d_26 - d_dev
                lo, hi = np.quantile(diffs, [0.025, 0.975])
                rows.append(
                    {
                        "section": "between_period_circular",
                        "label": f"h{h}_len{length}_{'circ' if circular else 'nonwrap'}",
                        "h": h,
                        "length": length,
                        "circular": circular,
                        "ordered_draws": 20000,
                        "observed": obs,
                        "resample_mean": float(diffs.mean()),
                        "lower": float(lo),
                        "upper": float(hi),
                    }
                )

    # 2. Exact enumeration of 3-month block draws for 1-month 2026 WIS contrast.
    d1 = ext_dist[(ext_dist.h == 1) & (ext_dist.month >= "2026-01")]
    months26 = sorted(d1.month.unique())
    m_uncent = np.asarray(
        [
            float(d1[(d1.month == m) & (d1.model == "scaled_index")]["wis"].mean())
            - float(d1[(d1.month == m) & (d1.model == "scaled_history")]["wis"].mean())
            for m in months26
        ],
        float,
    )
    m_cent = np.asarray(
        [
            float(d1[(d1.month == m) & (d1.model == "centered_index")]["wis"].mean())
            - float(
                d1[(d1.month == m) & (d1.model == "centered_history")]["wis"].mean()
            )
            for m in months26
        ],
        float,
    )
    m_chg = m_cent - m_uncent
    for circular in (False, True):
        n_starts = 11 if circular else 9
        grid = np.indices((n_starts, n_starts, n_starts, n_starts)).reshape(4, -1).T
        blocks = ((grid[:, :, None] + np.arange(3)) % 11).reshape(-1, 12)[:, :11]
        for cname, vec in (
            ("uncentered", m_uncent),
            ("centered", m_cent),
            ("change", m_chg),
        ):
            draws = vec[blocks].mean(axis=1)
            lo, hi = np.quantile(draws, [0.025, 0.975])
            rows.append(
                {
                    "section": "exact_wis_2026",
                    "label": f"{cname}_{'circ' if circular else 'nonwrap'}",
                    "h": 1,
                    "length": 3,
                    "circular": circular,
                    "ordered_draws": len(draws),
                    "observed": float(vec.mean()),
                    "resample_mean": float(draws.mean()),
                    "lower": float(lo),
                    "upper": float(hi),
                }
            )

    # 3. Direct current weather (index) minus prior-year weather substitution (imputed).
    for period, start, end in (
        ("dev_2024_2025", "2024-01", "2025-10"),
        ("jan_nov_2026", "2026-01", "2026-11"),
    ):
        sub = all_pts[(all_pts.month >= start) & (all_pts.month <= end)]
        for h in (1, 2, 3):
            sh = sub[sub.h == h]
            p_idx = (
                sh[sh.model == "index"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            p_imp = (
                sh[sh.model == "imputed"]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            act = (
                sh[sh.model == "index"]
                .pivot(index="month", columns="division", values="actual")[list(DIV)]
                .to_numpy(float)
            )
            ea = (np.log1p(p_idx) - np.log1p(act)) ** 2
            eb = (np.log1p(p_imp) - np.log1p(act)) ** 2
            obs = float(
                np.sqrt(ea.mean(axis=0)).mean() - np.sqrt(eb.mean(axis=0)).mean()
            )
            rng = np.random.default_rng(791)
            if period == "dev_2024_2025":
                i24 = _sample_blocks(rng, 12, 3, 20000)
                i25 = _sample_blocks(rng, 10, 3, 20000) + 12
                idx = np.concatenate([i24, i25], axis=1)
            else:
                idx = _sample_blocks(rng, 11, 3, 20000)
            draws = np.sqrt(ea[idx].mean(axis=1)).mean(axis=1) - np.sqrt(
                eb[idx].mean(axis=1)
            ).mean(axis=1)
            lo, hi = np.quantile(draws, [0.025, 0.975])
            rows.append(
                {
                    "section": "index_vs_imputed",
                    "label": f"{period}_h{h}",
                    "h": h,
                    "length": 3,
                    "circular": False,
                    "ordered_draws": 20000,
                    "observed": obs,
                    "resample_mean": float(draws.mean()),
                    "lower": float(lo),
                    "upper": float(hi),
                }
            )
    return pd.DataFrame(rows)


def _division_2026(ext_pts: pd.DataFrame) -> pd.DataFrame:
    """Rank divisions by Jan-Nov 2026 admissions with 1m history vs suitability errors."""
    p26 = ext_pts[(ext_pts.h == 1) & (ext_pts.month >= "2026-01")]
    p_sep = ext_pts[(ext_pts.h == 1) & (ext_pts.month >= "2026-09")]
    rows: list[dict[str, object]] = []
    for div in DIV:
        gh = p26[(p26.division == div) & (p26.model == "history")]
        gi = p26[(p26.division == div) & (p26.model == "index")]
        sh = p_sep[(p_sep.division == div) & (p_sep.model == "history")]
        si = p_sep[(p_sep.division == div) & (p_sep.model == "index")]
        rh = float(np.sqrt(((np.log1p(gh.point) - np.log1p(gh.actual)) ** 2).mean()))
        ri = float(np.sqrt(((np.log1p(gi.point) - np.log1p(gi.actual)) ** 2).mean()))
        rows.append(
            {
                "division": div,
                "admissions_jan_nov_2026": int(gh.actual.sum()),
                "history_log_rmse": rh,
                "index_log_rmse": ri,
                "delta_log_rmse": ri - rh,
                "history_sep_nov_mae": float((sh.point - sh.actual).abs().mean()),
                "index_sep_nov_mae": float((si.point - si.actual).abs().mean()),
            }
        )
    df = pd.DataFrame(rows).sort_values("admissions_jan_nov_2026", ascending=False)
    df.insert(0, "burden_rank", range(1, len(df) + 1))
    return df.reset_index(drop=True)


def run(dest: Path = NEW) -> None:
    """Build and verify all Reviewer-2 diagnostic CSVs and their manifest."""
    p_power = load_extended("power")
    dev_pts = pd.read_csv(T / "points.csv")
    dev_dist = pd.read_csv(NEW / "predictions.csv")
    ext_pts = pd.read_csv(dest / "holdout_2026_points.csv")
    ext_dist = pd.read_csv(dest / "holdout_2026_dist.csv")

    fixed_preds: dict[tuple[str, int], A] = {
        (name, h): _fixed(p_power, name, h)
        for h in (1, 2, 3)
        for name in ("history", "index")
    }

    wis_comp, cal_sens = _wis_components_and_sensitivity_2026(ext_dist)
    base_summary, base_paired = evaluate_simple_baselines(p_power.y, fixed_preds)
    frames = {
        "r2_matched_windows": _matched_windows_and_contrasts(
            dev_pts, ext_pts, p_power.y
        ),
        "r2_calibration_mechanism": _calibration_mechanism(
            p_power.y, fixed_preds, dev_dist, ext_dist
        ),
        "r2_calibration_monthly_2026": _calibration_monthly_2026(ext_dist),
        "r2_wis_components_2026": wis_comp,
        "r2_calibration_sensitivity_2026": cal_sens,
        "r2_centering_all_leads": _centering_all_leads(dev_dist, ext_dist),
        "r2_residual_windows_2026": _residual_windows_2026(p_power.y, fixed_preds),
        "r2_resampling_sensitivity": _resampling_sensitivity(
            dev_pts, ext_pts, ext_dist
        ),
        "r2_division_2026": _division_2026(ext_pts),
        "r2_simple_baselines": base_summary,
        "r2_simple_baselines_paired": base_paired,
    }
    dest.mkdir(parents=True, exist_ok=True)
    for key, frame in frames.items():
        frame.to_csv(
            dest / f"{key}.csv", index=False, float_format="%.12g", lineterminator="\n"
        )

    manifest = {
        "inputs": {
            "baselines.py": _sha256(HERE / "baselines.py"),
            "diagnostics_r2.py": _sha256(HERE / "diagnostics_r2.py"),
            "holdout_manifest.json": _sha256(dest / "holdout_manifest.json"),
        },
        "outputs": {f"{k}.csv": _sha256(dest / f"{k}.csv") for k in frames},
    }
    (dest / "r2_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    run(NEW)
    print("Generated Reviewer-2 diagnostic tables and r2_manifest.json.")
