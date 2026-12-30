"""Rebuild the Path A comparisons without editing historical outputs."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from calibration import empirical, nb
from design import (
    DIV,
    FROZEN,
    HERE,
    MONTHS,
    ROOT,
    A,
    fixed,
    load,
    missing_weather,
    tune,
)
from evaluation import paired, score_contrast, summarize

MODELS = (
    "history",
    "weather",
    "index",
    "daily",
    "aux",
    "linear",
    "thermal",
    "rawrain",
    "rain",
    "lograin",
    "both",
    "r_only",
    "t_only",
    "log_only",
    "year",
    "distributed",
    "lag_admit_history",
    "lag_admit_index",
    "older",
    "paired",
)
TUNED = (
    "history",
    "weather",
    "index",
    "daily",
    "thermal",
    "rain",
    "lograin",
    "linear",
    "both",
)


def table(
    y: A, p: A, h: int, name: str, choices: dict[int, str] | None = None
) -> pd.DataFrame:
    if not np.isfinite(p[24:]).all():
        raise ValueError(name)
    delay = int(name.startswith("lag_admit"))
    keys = range(24, len(y))
    return pd.DataFrame(
        {
            "model": name,
            "diagnostic": name == "year",
            "h": h,
            "month": np.repeat(MONTHS[24:], 8),
            "origin": np.repeat([MONTHS[t - h] for t in keys], 8),
            "admissions_cutoff": np.repeat([MONTHS[t - h - delay] for t in keys], 8),
            "choice": np.repeat([choices[t] if choices else "-" for t in keys], 8),
            "division": np.tile(DIV, len(keys)),
            "actual": y[24:].ravel(),
            "point": p[24:].ravel(),
        }
    )


def run(dest: Path) -> None:
    dest.mkdir(exist_ok=True, parents=True)
    locked = json.loads((FROZEN / "manifest.json").read_text())["outputs"]
    if (
        hashlib.sha256((FROZEN / "predictions.csv").read_bytes()).hexdigest()
        != locked["predictions.csv"]
    ):
        raise ValueError("Historical predictions changed")
    d = load()
    datasets = {s: load(site=s) for s in ["monthly", "headquarters"]}
    alternatives = {s: load(s) for s in ["original", "reverse"]}
    predictions = []
    dist = []
    contrasts = []
    sensitivity = []
    recent = []
    for h in (1, 2, 3):
        p: dict[str, A] = {}

        def add(
            name: str,
            z: A,
            choices: dict[int, str] | None = None,
            *,
            p: dict[str, A] = p,
            h: int = h,
        ) -> None:
            if name in p:
                raise ValueError(name)
            p[name] = z[24:]
            predictions.append(table(d.y, z, h, name, choices))

        add("imputed", missing_weather(d, h))
        last = np.arange(len(d.y))
        add("last", d.y[last - h])
        add("annual", d.y[last - 12])
        for name in MODELS:
            f = fixed(d, name, h)
            add(name, f.point, f.choice)
            if name in ("index", "history", "weather", "daily"):
                dist.append(empirical(d, f.point, h, name))
                if name in ("index", "history"):
                    dist.append(empirical(d, f.point, h, name, True))
                    dist.append(empirical(d, f.point, h, name, scaled=True))
                    recent.append(empirical(d, f.point, h, name, later=True))
                    recent.append(
                        empirical(d, f.point, h, name, later=True, scaled=True)
                    )
                    b = nb(d, h, name)
                    dist.append(b)
                    for kind, field in [("mean", "point"), ("median", "q50")]:
                        z = np.full_like(d.y, np.nan)
                        z[24:] = b[field].to_numpy().reshape(-1, 8)
                        add(f"nb_{kind}_{name}", z)
                if name == "index":
                    add("duan", (f.point + 1) * f.smear[:, None] - 1)
                    adjusted = f.point.copy()
                    for t in range(24, len(d.y)):
                        cal = slice(max(18, t - h - 11), t - h + 1)
                        factor = np.mean((d.y[cal] + 1) / (1 + f.point[cal]))
                        adjusted[t] = np.maximum(0, (1 + f.point[t]) * factor - 1)
                    add("past_smear", adjusted)
        for name in TUNED:
            best = tune(d, name, h)
            add("cv_" + name, best.point, best.choice)
        for site, series in datasets.items():
            for label in ["paired", "paired_daily", "dtr"]:
                add(site + "_" + label, fixed(series, label, h).point)
        for source, other in alternatives.items():
            for name in ["history", "index", "year"]:
                sensitivity.append(
                    table(other.y, fixed(other, name, h).point, h, name).assign(
                        source=source
                    )
                )
        comparisons = [
            ("history", "last"),
            ("history", "annual"),
            ("index", "history"),
            ("weather", "history"),
            ("year", "index"),
            ("older", "history"),
            ("imputed", "index"),
            ("lag_admit_index", "lag_admit_history"),
            ("daily", "index"),
            ("index", "rain"),
            ("index", "thermal"),
            ("index", "lograin"),
            ("index", "linear"),
            ("index", "aux"),
            ("cv_index", "cv_history"),
            ("cv_weather", "cv_history"),
            ("monthly_paired", "history"),
            ("monthly_paired", "headquarters_paired"),
            ("nb_mean_index", "nb_mean_history"),
            ("nb_median_index", "nb_median_history"),
        ]
        for model, base in comparisons:
            for l in (2, 3, 6):
                contrasts.append(
                    dict(
                        h=h,
                        model=model,
                        base=base,
                        length=l,
                        **paired(d.y[24:], p[model], p[base], l),
                    )
                )
    pts = pd.concat(predictions, ignore_index=True)
    pts["year"] = pts.month.str[:4]
    probs = pd.concat(dist, ignore_index=True)
    extra = pd.concat(sensitivity, ignore_index=True)
    changes = pd.DataFrame(contrasts)
    audit = pd.read_csv(FROZEN / "predictions.csv").query(
        "source=='forward' and model in ('history','suitability_history','weather_history')"
    )
    audit["residual"] = np.log1p(audit.actual) - np.log1p(audit.prediction)
    audit["is80"] = (
        audit.high
        - audit.low
        + 10
        * (
            (audit.low - audit.actual).clip(lower=0)
            + (audit.actual - audit.high).clip(lower=0)
        )
    )
    diagnostics = []
    for (m, period), g in audit.groupby(["model", "period"]):
        e = g.residual
        factor = np.exp(e).mean()
        diagnostics.append(
            {
                "model": m,
                "period": period,
                "n": len(g),
                "pooled": np.sqrt((e**2).mean()),
                "q80": np.quantile(abs(e), 0.8),
                "avg": e.mean(),
                "factor": factor,
                "posthoc": ((g.prediction + 1) * factor - 1).sum(),
                "width_share": (g.high - g.low).sum() / g.is80.sum(),
                "interval_n": g.is80.notna().sum(),
                "dhaka_share": g.loc[g.division == "Dhaka", "is80"].sum()
                / g.is80.sum(),
            }
        )
    late = pd.concat(recent, ignore_index=True)
    ref = probs.loc[
        (probs.month >= "2024-10") & probs.model.isin(late.model.unique())
    ].copy()
    late["model"] = "post2023_" + late.model
    restricted = pd.concat([ref, late], ignore_index=True)
    differences = []
    for h in (1, 2, 3):
        for score in ("wis", "wis_log"):
            full = probs.loc[probs.h == h].pivot(
                index=["month", "division"], columns="model", values=score
            )
            for kind in ("scaled", "local", "pool", "nb"):
                for length in (2, 3, 6):
                    a = full[kind + "_index"].to_numpy().reshape(22, 8)
                    reference = full[kind + "_history"].to_numpy().reshape(22, 8)
                    differences.append(
                        {
                            "h": h,
                            "family": kind,
                            "score": score,
                            "length": length,
                            **score_contrast(a, reference, length),
                        }
                    )
    frames = {
        "wis_paired": pd.DataFrame(differences),
        "later": summarize(restricted),
        "points": pts,
        "summary": summarize(pts),
        "years": summarize(pts, "year"),
        "divisions": summarize(pts, "division"),
        "paired": changes,
        "probabilities": probs,
        "scores": summarize(probs),
        "coverage": summarize(probs, "division"),
        "sources": summarize(extra, "source"),
        "diagnostics": pd.DataFrame(diagnostics),
    }
    for key, frame in frames.items():
        frame.to_csv(
            dest / f"{key}.csv", index=False, lineterminator="\n", float_format="%.12g"
        )

    def digest(f: Path) -> str:
        return hashlib.sha256(f.read_bytes()).hexdigest()

    inputs = [
        FROZEN / "panel.csv",
        FROZEN / "predictions.csv",
        FROZEN / "manifest.json",
        ROOT / "config/input_hashes.json",
        ROOT / "requirements-dev.txt",
        ROOT / "src/climate_mechanism.py",
        ROOT / "src/thermal.py",
        ROOT / "src/dengue/data.py",
        *sorted((ROOT / "data/raw").glob("nasa_*.csv")),
        *sorted((HERE / "inputs").rglob("*.csv")),
        *sorted(HERE.rglob("*.py")),
    ]
    manifest = {
        "files": {f.relative_to(ROOT).as_posix(): digest(f) for f in inputs},
        "tables": {k + ".csv": digest(dest / (k + ".csv")) for k in frames},
    }
    (dest / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    run(HERE / "tables")
