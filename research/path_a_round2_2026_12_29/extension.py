"""Second-round checks on the same rolling forecast dates. No new outcomes."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from comparison2 import GRID, inputs, ridge_checks, select
from nb_modes import Mode, fit, laplace
from previous import (
    HERE,
    MONTHS,
    ROOT,
    Panel,
    Q,
    T,
    check_previous,
    detail,
    load,
    paired,
    score_contrast,
    summarize,
    uniform,
)
from scipy.stats import nbinom


def count_panel(
    d: Panel, h: int, name: str, until: int = 46
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit each candidate once per split. Select using errors through the outer origin."""
    rows = []
    choices = []
    for scale in ["raw", "rate", "shifted"]:
        loss = np.full((len(d.y), 3, 8), np.nan)
        begin = 24 if scale == "shifted" else 10 + 2 * h
        for t in range(begin, until):
            args = inputs(d, name, h, t, scale)
            modes: dict[int, Mode] = {}
            for j, precision in enumerate((1,) if scale == "shifted" else GRID):
                mode = fit(*args, precision)
                modes[precision] = mode
                loss[t, j] = (np.log1p(mode.mu) - np.log1p(d.y[t])) ** 2
            if t < 24:
                continue
            methods = [(scale + str(k), k, False) for k in modes]
            if scale != "shifted":
                best, errors, n = select(loss, t, h)
                methods.append((scale + "_cv", best, False))
                methods.append((scale + "1_laplace", 1, True))
                if scale == "rate":
                    methods.append(("rate_cv_laplace", best, True))
                choices.append(
                    {
                        "scale": scale,
                        "family": name,
                        "h": h,
                        "month": MONTHS[t],
                        "last_inner": MONTHS[t - h],
                        "first_inner": MONTHS[t - h - n + 1],
                        "n_inner": n,
                        "precision": best,
                        **{f"loss_{k}": v for k, v in zip(GRID, errors, strict=True)},
                    }
                )
            for label, k, integrate in methods:
                fitted = modes[k]
                u = uniform(t, h)
                actual = d.y[t]
                if integrate:
                    point, q, pit = laplace(fitted, actual, Q, u)
                else:
                    point = fitted.mu
                    dist = nbinom(fitted.size, fitted.size / (fitted.size + point))
                    q = np.asarray(dist.ppf(Q[:, None]), float).T
                    pit = np.asarray(dist.cdf(actual - 1) + u * dist.pmf(actual), float)
                df = detail(
                    label + "_" + name, h, t, actual, point, q, pit, size=fitted.size
                )
                rows.append(
                    df.assign(
                        precision=k,
                        origin=MONTHS[t - h],
                        census="preliminary" if t - h < 22 else "final",
                    )
                )
    return pd.concat(rows, ignore_index=True), pd.DataFrame(choices)


def comparisons(rows: pd.DataFrame) -> pd.DataFrame:
    contrasts = []
    pairs = [
        ("rate1", "raw1"),
        ("rate_cv", "rate1"),
        ("raw_cv", "raw1"),
        ("shifted1", "raw1"),
        ("raw1_laplace", "raw1"),
        ("rate1_laplace", "rate1"),
        ("rate_cv_laplace", "rate_cv"),
        ("centered", "scaled"),
    ]
    for h, part in rows.groupby("h"):
        by = part.set_index(["month", "division", "model"]).sort_index()
        mat = {
            col: by[col].unstack("model")
            for col in ("point", "q50", "actual", "wis", "wis_log")
        }
        actual = mat["actual"].iloc[:, 0].to_numpy().reshape(22, 8)
        names = mat["point"].columns
        tests = [
            (model, model.removesuffix("_index") + "_history")
            for model in names
            if model.endswith("_index")
        ]
        tests.extend(
            (a + "_" + key, b + "_" + key)
            for a, b in pairs
            for key in ("index", "history")
        )
        for model, base in tests:
            for score in ("point", "wis", "wis_log", "q50"):
                a, b = [mat[score][m].to_numpy().reshape(22, 8) for m in [model, base]]
                if score == "q50":
                    a, b = np.abs(a - actual), np.abs(b - actual)
                for length in (2, 3, 6):
                    change = (
                        paired(actual, a, b, length)
                        if score == "point"
                        else score_contrast(a, b, length)
                    )
                    contrasts.append(
                        {
                            "model": model,
                            "base": base,
                            "h": h,
                            "metric": {"point": "macro", "q50": "median_mae"}.get(
                                score, score
                            ),
                            "length": length,
                            **change,
                        }
                    )
    return pd.DataFrame(contrasts)


NB2_QUANTILE_LEVELS: tuple[tuple[str, float], ...] = (
    ("q10", 0.10),
    ("q50", 0.50),
    ("q90", 0.90),
)


def _assert_nb2_parity(
    reproduced: pd.DataFrame, old: pd.DataFrame, boundary_tol: float = 1e-4
) -> None:
    """Verify legacy vs rebuilt NB2 parity with strict quantile self-consistency.

    Every rebuilt discrete quantile must equal ``nbinom.ppf`` evaluated at its own
    fitted ``(mu, size)`` so a tampered quantile with identical parameters fails
    strictly. Cross-platform 1-count mismatches are allowed only when the fitted
    parameters shift the discrete CDF across ``level`` within ``boundary_tol``
    (see issue #12).
    """
    keys = ["month", "division"]
    rep = reproduced.set_index(keys).sort_index()
    ref = old.set_index(keys).loc[rep.index]

    np.testing.assert_array_equal(
        rep["actual"].to_numpy(float), ref["actual"].to_numpy(float)
    )
    np.testing.assert_allclose(
        rep["point"].to_numpy(float), ref["point"].to_numpy(float), rtol=1e-4, atol=1e-4
    )
    if "size" in ref.columns and "size" in rep.columns:
        np.testing.assert_allclose(
            rep["size"].to_numpy(float),
            ref["size"].to_numpy(float),
            rtol=1e-4,
            atol=1e-4,
        )

    rep_mu = rep["point"].to_numpy(float)
    rep_size = rep["size"].to_numpy(float)
    rep_prob = rep_size / (rep_size + rep_mu)

    for col, level in NB2_QUANTILE_LEVELS:
        new_q = rep[col].to_numpy(float)
        old_q = ref[col].to_numpy(float)
        # Every rebuilt quantile must be justified by its own fitted (mu, size).
        expected_new_q = np.asarray(nbinom.ppf(level, rep_size, rep_prob), float)
        np.testing.assert_array_equal(
            new_q,
            expected_new_q,
            err_msg=f"Rebuilt NB2 {col} does not match nbinom.ppf of its own fitted parameters",
        )
        diff = np.abs(new_q - old_q)
        bad_idx = np.flatnonzero(diff > 0)
        for raw_pos in bad_idx:
            pos = int(raw_pos)
            month, division = rep.index[pos]
            mu = float(rep_mu[pos])
            size = float(rep_size[pos])
            prob = float(rep_prob[pos])
            q_lo = int(min(old_q[pos], new_q[pos]))
            q_hi = int(max(old_q[pos], new_q[pos]))
            cdf_prev = float(nbinom.cdf(q_lo - 1, size, prob))
            cdf_lo = float(nbinom.cdf(q_lo, size, prob))
            cdf_hi = float(nbinom.cdf(q_hi, size, prob))
            msg = (
                f"NB2 discrete quantile boundary diagnostic ({rep['model'].iloc[pos]}, "
                f"h={int(rep['h'].iloc[pos])}, {month}, {division}, {col}@{level}): "
                f"rebuilt={int(new_q[pos])} vs legacy={int(old_q[pos])}; "
                f"mu={mu:.7f}, size={size:.11f}; "
                f"CDF({q_lo - 1})={cdf_prev:.8f}, CDF({q_lo})={cdf_lo:.8f}, CDF({q_hi})={cdf_hi:.8f}"
            )
            print(msg, flush=True)
            if int(diff[pos]) != 1 or abs(cdf_lo - level) > boundary_tol:
                raise AssertionError(
                    f"Unexpected NB2 discrete quantile mismatch: {msg}"
                )


def run(dest: Path) -> None:
    check_previous()
    d = load()
    historical = pd.read_csv(T / "probabilities.csv")
    ridge = ridge_checks(d)
    keys = ["month", "division", "model", "h"]
    scaled = (
        ridge.loc[ridge.model.str.startswith("scaled_")].set_index(keys).sort_index()
    )
    reference = historical.set_index(keys).loc[scaled.index]
    for col in ("point", "actual", "q10", "q50", "q90", "wis", "wis_log"):
        np.testing.assert_allclose(scaled[col], reference[col], rtol=1e-8, atol=1e-8)
    # Allow a single floating-point tie step (1/65) in cross-platform scaled ranks
    # while requiring identical 10-bin histogram counts (see issue #8).
    np.testing.assert_allclose(scaled["pit"], reference["pit"], atol=1.0 / 65.0)
    for (h_val, mod), grp in scaled.reset_index().groupby(["h", "model"]):
        ref_grp = reference.reset_index().query("h == @h_val and model == @mod")
        np.testing.assert_array_equal(
            np.histogram(grp["pit"], np.linspace(0, 1, 11))[0],
            np.histogram(ref_grp["pit"], np.linspace(0, 1, 11))[0],
        )
    data = [ridge]
    choices = []
    for h in [1, 2, 3]:
        for name in ("history", "index"):
            new, grid = count_panel(d, h, name)
            old = historical.query(
                "model==@original and h==@h",
                local_dict={"h": h, "original": "nb_" + name},
            )
            reproduced = new.loc[new.model == "raw1_" + name]
            _assert_nb2_parity(reproduced, old)
            choices.append(grid)
            data.append(new)
    rows = pd.concat(data, ignore_index=True)
    rows["year"] = rows.month.str[:4]
    rows["origin"] = rows.origin.fillna(
        rows.apply(lambda x: MONTHS[MONTHS.index(x.month) - x.h], axis=1)
    )
    rows["precision"] = rows.precision.fillna(0).astype(int)
    rows["census"] = rows.census.fillna("none")
    if (
        rows.isna().any().any()
        or not rows.groupby(["h", "model"]).size().eq(176).all()
        or rows.duplicated(["h", "model", "month", "division"]).any()
    ):
        raise ValueError("Unexpected comparison keys")
    scores = summarize(rows)
    hist = []
    for (lead, key), g in rows.groupby(["h", "model"]):
        bins = np.histogram(g.pit, np.linspace(0, 1, 11))[0]
        if bins.sum() != 176:
            raise ValueError("PIT outside range")
        hist.append(
            {"h": lead, "model": key, **{f"bin_{i + 1}": n for i, n in enumerate(bins)}}
        )
    points = pd.read_csv(T / "points.csv")
    ridge = points.query("model in ['cv_history','cv_index']").drop_duplicates(
        ["model", "month", "h"]
    )[["model", "month", "origin", "h", "choice"]]
    frames = {
        "predictions": rows,
        "scores": scores,
        "year": summarize(rows, "year"),
        "division": summarize(rows, "division"),
        "selection": pd.concat(choices, ignore_index=True),
        "ridge_choices": ridge,
        "contrasts": comparisons(rows),
        "ranks": pd.DataFrame(hist),
    }
    dest.mkdir(exist_ok=True, parents=True)
    for key, frame in frames.items():
        frame.to_csv(
            dest / f"{key}.csv", index=False, float_format="%.12g", lineterminator="\n"
        )

    def digest(f: Path) -> str:
        return hashlib.sha256(f.read_bytes()).hexdigest()

    sources = [
        *sorted(HERE.glob("*.py")),
        T / "manifest.json",
        HERE / "template.md",
        HERE / "workshop.md",
        HERE / "references.txt",
        *sorted((HERE / "evidence").glob("*.csv")),
    ]
    manifest = {
        "inputs": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
        "outputs": {f"{k}.csv": digest(dest / f"{k}.csv") for k in frames},
    }
    (dest / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    run(HERE / "tables")
