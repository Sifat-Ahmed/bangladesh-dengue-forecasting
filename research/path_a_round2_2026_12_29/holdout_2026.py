"""Frozen-model out-of-sample evaluation for November 2025 through November 2026."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from comparison2 import GRID, TIE_TOL
from nb_modes import Mode
from nb_modes import fit as nb_fit
from nb_modes import laplace as nb_laplace
from numpy.typing import NDArray
from previous import DIV, HERE, ROOT, A, Panel, Q, T, design, ridge, wis
from scipy.stats import nbinom

from climate_mechanism import temperature_vectorial_kernel as thermal

HOLDOUT = HERE / "holdout"
MONTHS_EXT = (
    pd.date_range("2022-01-01", "2026-11-01", freq="MS").strftime("%Y-%m").tolist()
)
N_MONTHS = len(MONTHS_EXT)
EVAL_START = 46  # 2025-11
JAN_2026 = 48  # 2026-01
SEP_2026 = 56  # 2026-09


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inputs() -> None:
    manifest = json.loads((HOLDOUT / "hashes.json").read_text(encoding="utf8"))
    for rel, expected in manifest["holdout_inputs"].items():
        if _sha256(HOLDOUT / rel) != expected:
            raise ValueError(f"Holdout input hash mismatch: {rel}")


def _matrix(frame: pd.DataFrame, key: str) -> A:
    x = frame.pivot(index="month", columns="division", values=key)
    if list(x.index) != MONTHS_EXT or tuple(x.columns) != DIV or x.isna().any().any():
        raise ValueError(f"Incomplete extended panel for {key}")
    return x.to_numpy(float, copy=True)


def load_extended(site: str = "power") -> Panel:
    verify_inputs()
    adm = pd.read_csv(HOLDOUT / "admissions_2022_2026.csv")
    y = _matrix(adm, "admissions")
    # Confirm exact identity with frozen 2022-01..2025-10 forward panel.
    frozen = pd.read_csv(ROOT / "research/paper_2026_12_28/tables/panel.csv").query(
        "source=='forward'"
    )
    f_mat = frozen.pivot(index="month", columns="division", values="admissions")[
        list(DIV)
    ]
    np.testing.assert_array_equal(y[:46], f_mat.to_numpy(float))

    if site == "power":
        lock = json.loads((ROOT / "config/input_hashes.json").read_text())
        cols = []
        for div in DIV:
            name = f"data/raw/nasa_{div.lower()}_daily.csv"
            if _sha256(ROOT / name) != lock[name]:
                raise ValueError(name)
            old = pd.read_csv(ROOT / name, parse_dates=["date"]).set_index("date")
            old = old.loc["2022-01-01":"2025-10-31"]
            old_df = pd.DataFrame(
                {
                    "T2M": old["Daily Temperatures (°C)TA"],
                    "RH2M": old["Relative Humidity (%)RHA"],
                    "PRECTOTCORR": old["Rainfall (mm) RA"],
                    "WS2M": old["Wind velocity (m/s)WSA"],
                }
            )
            raw_json = json.loads(
                (
                    HOLDOUT / "power" / f"power_{div.lower()}_202510_202611.json"
                ).read_text(encoding="utf8")
            )
            fill = raw_json["header"]["fill_value"]
            new_df = pd.DataFrame(raw_json["properties"]["parameter"])[
                ["T2M", "RH2M", "PRECTOTCORR", "WS2M"]
            ]
            if (new_df == fill).any().any():
                raise ValueError(f"NASA POWER fill value in {div}")
            new_df.index = pd.to_datetime(new_df.index, format="%Y%m%d")
            new_df = new_df.sort_index()
            np.testing.assert_allclose(
                old_df.loc["2025-10-01":"2025-10-31"].to_numpy(),
                new_df.loc["2025-10-01":"2025-10-31"].to_numpy(),
                atol=1e-12,
            )
            full = pd.concat([old_df, new_df.loc["2025-11-01":"2026-11-30"]])
            expected_dates = pd.date_range("2022-01-01", "2026-11-30", freq="D")
            if not full.index.equals(expected_dates) or full.isna().any().any():
                raise ValueError(f"Incomplete NASA POWER dates for {div}")
            t_m = full["T2M"].resample("MS").mean().to_numpy()
            r_m = full["PRECTOTCORR"].resample("MS").sum().to_numpy()
            rh_m = full["RH2M"].resample("MS").mean().to_numpy()
            w_m = full["WS2M"].resample("MS").mean().to_numpy()
            daily_k = full["T2M"].map(thermal).resample("MS").mean().to_numpy()
            month_k = np.vectorize(thermal, otypes=[float])(t_m)
            dtr = np.full(N_MONTHS, np.nan)
            cols.append(np.stack([t_m, r_m, rh_m, w_m, daily_k, month_k, dtr], axis=1))
        return Panel(y, np.stack(cols, axis=1))
    if site in ("monthly", "headquarters"):
        df = pd.read_csv(HOLDOUT / f"era5_{site}_2022_2026.csv")
        t, r, rh, w, dk, dtr = [
            _matrix(df, c)
            for c in (
                "temperature_c",
                "rain_mm",
                "humidity_percent",
                "wind_ms",
                "daily_mean_kernel",
                "dtr_c",
            )
        ]
        mk = np.vectorize(thermal, otypes=[float])(t)
        return Panel(y, np.stack([t, r, rh, w, dk, mk, dtr], axis=2))
    raise ValueError(site)


def _fixed(d: Panel, model: str, h: int, lag: str = "main", alpha: float = 10.0) -> A:
    x, start, delay = design(d, model, h, lag)
    point = np.full_like(d.y, np.nan)
    for t in range(start + h + delay + 5, len(x)):
        end = t - h - delay
        train = slice(start, end + 1)
        point[t], _ = ridge(x[train], d.y[train], x[t], alpha)
    return point


def _missing_weather(d: Panel, h: int) -> A:
    x, start, _ = design(d, "index", h)
    point = np.full_like(d.y, np.nan)
    for t in range(24, len(d.y)):
        origin = t - h
        train = slice(start, origin + 1)
        current = x[t].copy()
        current[:, 6:8] = x[t - 12, :, 6:8]
        point[t], _ = ridge(x[train], d.y[train], current, 10.0)
    return point


def _tuned(d: Panel, model: str, h: int) -> tuple[A, list[dict[str, object]]]:
    lags = ["main"] if model == "history" else ["main", "prior", "shift"]
    specs = [(lg, a) for lg in lags for a in (1.0, 10.0, 100.0)]
    options = [_fixed(d, model, h, lg, a) for lg, a in specs]
    point = np.full_like(d.y, np.nan)
    choices: list[dict[str, object]] = []
    for t in range(24, len(d.y)):
        inner = slice(max(5 + h + 5 + h, t - h - 11), t - h + 1)

        def loss(idx: int, inner: slice = inner) -> float:
            p = options[idx]
            err = np.log1p(d.y[inner]) - np.log1p(p[inner])
            return float(np.mean(np.sqrt(np.mean(err * err, axis=0))))

        best_idx = min(range(len(options)), key=loss)
        point[t] = options[best_idx][t]
        if t >= EVAL_START:
            lg, a = specs[best_idx]
            choices.append(
                {
                    "model": f"cv_{model}",
                    "h": h,
                    "month": MONTHS_EXT[t],
                    "origin": MONTHS_EXT[t - h],
                    "penalty": int(a),
                    "lag": lg,
                }
            )
    return point, choices


def _residual_dist(y: A, p: A, t: int, h: int, center: bool) -> tuple[A, A]:
    stop = t - h + 1
    cal = slice(max(18, stop - 12), stop)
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
        samples = np.where(e_adj == 0, p[t], samples)
    q = np.quantile(samples, Q, axis=0, method="inverted_cdf").T
    u = np.random.default_rng(29122026 + 100 * h + t).random(8)
    below = (samples < y[t] - TIE_TOL).sum(axis=0)
    ties = (np.abs(samples - y[t]) <= TIE_TOL).sum(axis=0)
    rank = (below + u * (ties + 1)) / (len(samples) + 1)
    return q, rank


def _nb2_holdout(
    d: Panel, h: int, name: str
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    pop_final = (
        pd.read_csv(ROOT / "research/path_a_2026_12_29/inputs/population.csv")
        .set_index("division")
        .loc[list(DIV), "population"]
        .to_numpy(float)
    )
    pop_prelim = (
        pd.read_csv(ROOT / "research/path_a_2026_12_29/inputs/preliminary.csv")
        .set_index("division")
        .loc[list(DIV), "population"]
        .to_numpy(float)
    )
    rows: list[dict[str, object]] = []
    choices: list[dict[str, object]] = []
    for scale in ("raw", "rate"):
        loss = np.full((N_MONTHS, len(GRID), 8), np.nan)
        begin = 10 + 2 * h
        for t in range(begin, N_MONTHS):
            origin = t - h
            pop = pop_prelim if MONTHS_EXT[origin] < "2023-11" else pop_final
            x, start, _ = design(d, name, h)
            if scale == "rate":
                millions = pop / 1e6
                z = np.log1p(d.y[: origin + 1] / millions)
                a = np.arange(start, t + 1) - h
                x[start : t + 1, :, 4] = z[a]
                x[start : t + 1, :, 5] = np.stack([z[a - j] for j in range(6)]).mean(
                    axis=0
                )
            train = slice(start, origin + 1)
            modes: dict[int, Mode] = {}
            for j, prec in enumerate(GRID):
                mode = nb_fit(x[train], d.y[train], x[t], pop, float(prec))
                modes[prec] = mode
                loss[t, j] = (np.log1p(mode.mu) - np.log1p(d.y[t])) ** 2
            if t < EVAL_START:
                continue
            inner_begin = max(10 + 2 * h, t - h - 11)
            part = loss[inner_begin : t - h + 1]
            scores = np.sqrt(part.mean(axis=0)).mean(axis=1)
            best_prec = GRID[int(np.argmin(scores))]
            choices.append(
                {
                    "model": f"nb_{scale}_cv_{name}",
                    "h": h,
                    "month": MONTHS_EXT[t],
                    "origin": MONTHS_EXT[origin],
                    "penalty": int(best_prec),
                    "lag": "main",
                }
            )
            specs: list[tuple[str, int, bool]] = [
                (f"nb_{scale}1_{name}", 1, False),
                (f"nb_{scale}_cv_{name}", best_prec, False),
            ]
            if scale == "rate":
                specs.append((f"nb_rate_cv_laplace_{name}", best_prec, True))
            u = np.random.default_rng(29122026 + 100 * h + t).random(8)
            actual = d.y[t]
            for label, prec, integrate in specs:
                fitted = modes[prec]
                if integrate:
                    point, q, pit = nb_laplace(fitted, actual, Q, u)
                else:
                    point = fitted.mu
                    dist = nbinom(fitted.size, fitted.size / (fitted.size + point))
                    q = np.asarray(dist.ppf(Q[:, None]), float).T
                    pit = np.asarray(dist.cdf(actual - 1) + u * dist.pmf(actual), float)
                w_cnt = wis(actual, q, log=False)
                w_log = wis(actual, q, log=True)
                cov = (q[:, 1] <= actual) & (actual <= q[:, 5])
                wid = q[:, 5] - q[:, 1]
                for i, div in enumerate(DIV):
                    rows.append(
                        {
                            "h": h,
                            "model": label,
                            "month": MONTHS_EXT[t],
                            "division": div,
                            "actual": float(actual[i]),
                            "point": float(point[i]),
                            "q05": float(q[i, 0]),
                            "q10": float(q[i, 1]),
                            "q25": float(q[i, 2]),
                            "q50": float(q[i, 3]),
                            "q75": float(q[i, 4]),
                            "q90": float(q[i, 5]),
                            "q95": float(q[i, 6]),
                            "wis": float(w_cnt[i]),
                            "wis_log": float(w_log[i]),
                            "covered": bool(cov[i]),
                            "width": float(wid[i]),
                            "pit": float(pit[i]),
                            "precision": int(prec),
                        }
                    )
    return rows, choices


def _blocks_11(length: int) -> NDArray[np.int64]:
    rng = np.random.default_rng(30122026)
    n = 11
    first = rng.integers(0, n - length + 1, (4000, (n + length - 1) // length, 1))
    return (first + np.arange(length)).reshape(4000, -1)[:, :n]


def _paired_2026(pts: pd.DataFrame, dst: pd.DataFrame) -> pd.DataFrame:
    p26 = pts[pts.month >= "2026-01"]
    d26 = dst[dst.month >= "2026-01"]
    rows = []
    for h in (1, 2, 3):
        for m, b in [
            ("index", "history"),
            ("index", "aux"),
            ("weather", "history"),
            ("cv_index", "cv_history"),
            ("imputed", "index"),
            ("era5_dist_paired", "era5_hq_paired"),
        ]:
            a = (
                p26[(p26.h == h) & (p26.model == m)]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            bb = (
                p26[(p26.h == h) & (p26.model == b)]
                .pivot(index="month", columns="division", values="point")[list(DIV)]
                .to_numpy(float)
            )
            y = (
                p26[(p26.h == h) & (p26.model == m)]
                .pivot(index="month", columns="division", values="actual")[list(DIV)]
                .to_numpy(float)
            )
            ea = (np.log1p(a) - np.log1p(y)) ** 2
            eb = (np.log1p(bb) - np.log1p(y)) ** 2
            delta = float(
                np.sqrt(ea.mean(axis=0)).mean() - np.sqrt(eb.mean(axis=0)).mean()
            )
            wins = int((ea.mean(axis=1) < eb.mean(axis=1)).sum())
            for length in (2, 3):
                idx = _blocks_11(length)
                draws = np.sqrt(ea[idx].mean(axis=1)).mean(axis=1) - np.sqrt(
                    eb[idx].mean(axis=1)
                ).mean(axis=1)
                lo, hi = np.quantile(draws, [0.025, 0.975])
                rows.append(
                    {
                        "h": h,
                        "metric": "macro",
                        "model": m,
                        "base": b,
                        "length": length,
                        "delta": delta,
                        "lower": float(lo),
                        "upper": float(hi),
                        "wins": wins,
                    }
                )
        for m, b in [
            ("centered_index", "centered_history"),
            ("scaled_index", "scaled_history"),
            ("centered_history", "nb_rate_cv_history"),
            ("nb_rate_cv_index", "nb_rate_cv_history"),
            ("nb_rate1_index", "nb_rate1_history"),
        ]:
            for col in ("wis", "wis_log"):
                a = (
                    d26[(d26.h == h) & (d26.model == m)]
                    .pivot(index="month", columns="division", values=col)[list(DIV)]
                    .to_numpy(float)
                )
                bb = (
                    d26[(d26.h == h) & (d26.model == b)]
                    .pivot(index="month", columns="division", values=col)[list(DIV)]
                    .to_numpy(float)
                )
                diff = (a - bb).mean(axis=1)
                wins = int((diff < 0).sum())
                for length in (2, 3):
                    draws = diff[_blocks_11(length)].mean(axis=1)
                    lo, hi = np.quantile(draws, [0.025, 0.975])
                    rows.append(
                        {
                            "h": h,
                            "metric": col,
                            "model": m,
                            "base": b,
                            "length": length,
                            "delta": float(diff.mean()),
                            "lower": float(lo),
                            "upper": float(hi),
                            "wins": wins,
                        }
                    )
    return pd.DataFrame(rows)


def _summarize_point(df: pd.DataFrame, window: str) -> pd.DataFrame:
    out = []
    for (h, model), g in df.groupby(["h", "model"]):
        sq = (np.log1p(g.point) - np.log1p(g.actual)) ** 2
        macro = float(np.sqrt(sq.groupby(g.division).mean()).mean())
        mae = float((g.point - g.actual).abs().mean())
        tot_p = float(g.point.sum())
        tot_a = float(g.actual.sum())
        out.append(
            {
                "window": window,
                "h": h,
                "model": model,
                "n": len(g),
                "macro": macro,
                "mae": mae,
                "total": tot_p,
                "observed": tot_a,
                "bias": float(100.0 * (tot_p / tot_a - 1.0)),
            }
        )
    return pd.DataFrame(out)


def _summarize_dist(df: pd.DataFrame, window: str) -> pd.DataFrame:
    out = []
    for (h, model), g in df.groupby(["h", "model"]):
        sq = (np.log1p(g.point) - np.log1p(g.actual)) ** 2
        macro = float(np.sqrt(sq.groupby(g.division).mean()).mean())
        mae = float((g.point - g.actual).abs().mean())
        mae_med = float((g.q50 - g.actual).abs().mean())
        tot_p = float(g.point.sum())
        tot_a = float(g.actual.sum())
        out.append(
            {
                "window": window,
                "h": h,
                "model": model,
                "n": len(g),
                "macro": macro,
                "mae": mae,
                "mae_median": mae_med,
                "total": tot_p,
                "observed": tot_a,
                "bias": float(100.0 * (tot_p / tot_a - 1.0)),
                "wis": float(g.wis.mean()),
                "wis_log": float(g.wis_log.mean()),
                "coverage": float(g.covered.mean()),
                "width": float(g.width.mean()),
                "max_q95": float(g.q95.max()),
                "pit_low10": int((g.pit < 0.1).sum()),
                "pit_high10": int((g.pit >= 0.9).sum()),
            }
        )
    return pd.DataFrame(out)


def run(dest: Path) -> None:
    p_power = load_extended("power")
    p_era5_dist = load_extended("monthly")
    p_era5_hq = load_extended("headquarters")
    y = p_power.y

    # Verify exact reproduction of frozen 2024-01..2025-10 1-month forecasts.
    ref_pts = pd.read_csv(T / "points.csv")
    for m_name in ("history", "index"):
        arr = _fixed(p_power, m_name, 1)
        ref = ref_pts.query("h==1 and model==@m_name").pivot(
            index="month", columns="division", values="point"
        )[list(DIV)]
        np.testing.assert_allclose(
            arr[24:46], ref.to_numpy(float), rtol=1e-9, atol=1e-9
        )

    point_rows: list[dict[str, object]] = []
    dist_rows: list[dict[str, object]] = []
    choice_rows: list[dict[str, object]] = []

    for h in (1, 2, 3):
        cv_hist, ch_hist = _tuned(p_power, "history", h)
        cv_idx, ch_idx = _tuned(p_power, "index", h)
        cv_wx, ch_wx = _tuned(p_power, "weather", h)
        cv_th, ch_th = _tuned(p_power, "thermal", h)
        choice_rows.extend([*ch_hist, *ch_idx, *ch_wx, *ch_th])
        preds: dict[str, A] = {
            "last": np.vstack([np.full((h, 8), np.nan), y[:-h]]),
            "annual": np.vstack([np.full((12, 8), np.nan), y[:-12]]),
            "history": _fixed(p_power, "history", h),
            "weather": _fixed(p_power, "weather", h),
            "index": _fixed(p_power, "index", h),
            "older": _fixed(p_power, "older", h),
            "imputed": _missing_weather(p_power, h),
            "lag_admit_history": _fixed(p_power, "lag_admit_history", h),
            "lag_admit_index": _fixed(p_power, "lag_admit_index", h),
            "aux": _fixed(p_power, "aux", h),
            "thermal": _fixed(p_power, "thermal", h),
            "rain": _fixed(p_power, "rain", h),
            "daily": _fixed(p_power, "daily", h),
            "distributed": _fixed(p_power, "distributed", h),
            "year_2023": _fixed(p_power, "year", h),
            "cv_history": cv_hist,
            "cv_index": cv_idx,
            "cv_weather": cv_wx,
            "cv_thermal": cv_th,
            "power_paired": _fixed(p_power, "paired", h),
            "era5_hq_paired": _fixed(p_era5_hq, "paired", h),
            "era5_dist_paired": _fixed(p_era5_dist, "paired", h),
            "era5_dist_dtr": _fixed(p_era5_dist, "dtr", h),
        }
        for m_name, arr in preds.items():
            for t in range(EVAL_START, N_MONTHS):
                for i, div in enumerate(DIV):
                    point_rows.append(
                        {
                            "h": h,
                            "model": m_name,
                            "month": MONTHS_EXT[t],
                            "division": div,
                            "actual": float(y[t, i]),
                            "point": float(arr[t, i]),
                        }
                    )
        for base_name in ("history", "index"):
            arr = preds[base_name]
            for center, prefix in ((False, "scaled"), (True, "centered")):
                for t in range(EVAL_START, N_MONTHS):
                    q, rank = _residual_dist(y, arr, t, h, center=center)
                    w_cnt = wis(y[t], q, log=False)
                    w_log = wis(y[t], q, log=True)
                    cov = (q[:, 1] <= y[t]) & (y[t] <= q[:, 5])
                    wid = q[:, 5] - q[:, 1]
                    for i, div in enumerate(DIV):
                        dist_rows.append(
                            {
                                "h": h,
                                "model": f"{prefix}_{base_name}",
                                "month": MONTHS_EXT[t],
                                "division": div,
                                "actual": float(y[t, i]),
                                "point": float(arr[t, i]),
                                "q05": float(q[i, 0]),
                                "q10": float(q[i, 1]),
                                "q25": float(q[i, 2]),
                                "q50": float(q[i, 3]),
                                "q75": float(q[i, 4]),
                                "q90": float(q[i, 5]),
                                "q95": float(q[i, 6]),
                                "wis": float(w_cnt[i]),
                                "wis_log": float(w_log[i]),
                                "covered": bool(cov[i]),
                                "width": float(wid[i]),
                                "pit": float(rank[i]),
                                "precision": 10,
                            }
                        )
        for base_name in ("history", "index"):
            nb_rows, nb_choices = _nb2_holdout(p_power, h, base_name)
            dist_rows.extend(nb_rows)
            choice_rows.extend(nb_choices)

    pts = pd.DataFrame(point_rows)
    dst = pd.DataFrame(dist_rows)
    chc = pd.DataFrame(choice_rows)
    windows = [
        ("jan26_nov26", "2026-01"),
        ("nov25_nov26", "2025-11"),
        ("sep26_nov26", "2026-09"),
    ]
    pt_sum = pd.concat(
        [_summarize_point(pts[pts.month >= start], w) for w, start in windows],
        ignore_index=True,
    )
    dt_sum = pd.concat(
        [_summarize_dist(dst[dst.month >= start], w) for w, start in windows],
        ignore_index=True,
    )
    paired_df = _paired_2026(pts, dst)

    frames = {
        "holdout_2026_points": pts,
        "holdout_2026_dist": dst,
        "holdout_2026_summary": pt_sum,
        "holdout_2026_dist_summary": dt_sum,
        "holdout_2026_paired": paired_df,
        "holdout_2026_choices": chc,
    }
    dest.mkdir(parents=True, exist_ok=True)
    for key, frame in frames.items():
        frame.to_csv(
            dest / f"{key}.csv", index=False, float_format="%.12g", lineterminator="\n"
        )
    manifest = {
        "inputs": {
            "holdout/hashes.json": _sha256(HOLDOUT / "hashes.json"),
            "holdout_2026.py": _sha256(HERE / "holdout_2026.py"),
        },
        "outputs": {f"{k}.csv": _sha256(dest / f"{k}.csv") for k in frames},
    }
    (dest / "holdout_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    run(HERE / "tables")
    print("Generated 2026 frozen-model holdout tables and manifest.")
