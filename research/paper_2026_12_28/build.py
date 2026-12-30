"""Rebuild the dated analysis without modifying the frozen pipeline."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from replay import SPECS, replay
from scores import tables
from sources import HERE, MONTHS, REVIEW, ROOT, build_counts, read_daily, series_for

from dengue.data import Series, sha256
from dengue.fitting import fit, predict


def sensitivity(panel: list[Series], source: str, rows: pd.DataFrame) -> pd.DataFrame:
    """Scenario changes enter both earlier 2025 training rows and each test month."""
    scores = []
    for name, spec in SPECS.items():
        if not name.endswith("_switch"):
            continue
        ref = rows.loc[
            (rows.model == name.removesuffix("_switch")) & (rows.month >= "2025-01")
        ]
        err = np.log1p(ref.actual) - np.log1p(ref.prediction)
        base = np.sqrt((err**2).groupby(ref.division).mean()).mean()
        for switch in (0.0, 0.5, 1.0):
            new = replace(spec, switch_2025=switch)
            pieces = []
            for i in range(36, len(MONTHS)):
                train = fit(panel, str(MONTHS[i - 1].date()), new)
                dt = str(MONTHS[i].date())
                pieces.append(predict(train, panel, dt, dt))
            all_rows = pd.concat(pieces, ignore_index=True)
            err = np.log1p(all_rows.actual) - np.log1p(all_rows.predicted)
            value = np.sqrt((err**2).groupby(all_rows.division).mean()).mean()
            scores.append(
                {
                    "source": source,
                    "model": name,
                    "switch_2025": switch,
                    "n": len(all_rows),
                    "baseline": base,
                    "macro_log_rmse": value,
                    "delta": value - base,
                }
            )
    return pd.DataFrame(scores)


def build(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    locked = json.loads((ROOT / "config/input_hashes.json").read_text())
    for f, digest in locked.items():
        if sha256(ROOT / f) != digest:
            raise ValueError(f"Frozen input changed: {f}")
    daily = read_daily()
    predictions = []
    checks = []
    data = []
    for source, frame in [
        ("forward", build_counts(daily)),
        ("reverse", build_counts(daily, reverse=True)),
        ("original", None),
    ]:
        panel = series_for(frame)
        pred = replay(panel, source)
        predictions.append(pred)
        checks.append(sensitivity(panel, source, pred))
        for s in panel:
            data.append(
                pd.DataFrame(
                    {
                        "source": source,
                        "month": MONTHS.strftime("%Y-%m"),
                        "division": s.division,
                        "admissions": s.cases,
                        "temperature_c": s.climate[:, 0],
                        "rain_mm": s.climate[:, 1],
                        "humidity_percent": s.climate[:, 2],
                        "wind_ms": s.climate[:, 3],
                    }
                )
            )
    rows = pd.concat(predictions, ignore_index=True)
    outputs = {
        "predictions": rows,
        "scenarios": pd.concat(checks),
        "panel": pd.concat(data),
        **tables(rows),
    }
    for k, v in outputs.items():
        v.to_csv(
            out / f"{k}.csv", index=False, float_format="%.12g", lineterminator="\n"
        )
    files = [
        *sorted(HERE.glob("*.py")),
        *sorted((REVIEW / "inputs").glob("*")),
        REVIEW / "paired_folds.csv",
        REVIEW / "summary.csv",
        REVIEW / "national_check.csv",
        ROOT / "config/input_hashes.json",
        ROOT / "requirements.txt",
        ROOT / "src/dengue/data.py",
        ROOT / "src/dengue/fitting.py",
        ROOT / "src/climate_mechanism.py",
        ROOT / "src/thermal.py",
    ]
    manifest = {
        "inputs_and_code": {f.relative_to(ROOT).as_posix(): sha256(f) for f in files},
        "outputs": {k + ".csv": sha256(out / f"{k}.csv") for k in outputs},
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    build(HERE / "tables")
