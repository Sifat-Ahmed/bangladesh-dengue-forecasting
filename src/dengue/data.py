"""Pinned input loading and validation; no synthetic climate fallback."""

from __future__ import annotations

import hashlib
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.typing import NDArray

COMMIT = "fdab7e07f8d6c2bf8c1af03f3c3789db4343d161"
BASE = f"https://raw.githubusercontent.com/prottoy94/Machine_Learning_Project/{COMMIT}/"
DIVISIONS = (
    "Barishal",
    "Chattogram",
    "Dhaka",
    "Khulna",
    "Mymensingh",
    "Rajshahi",
    "Rangpur",
    "Sylhet",
)


@dataclass
class Series:
    division: str
    dates: pd.DatetimeIndex
    cases: NDArray[np.float64]
    climate: NDArray[np.float64]
    shares: NDArray[np.float64]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(root: Path) -> None:
    raw = root / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    names = {"panel.csv": "nasa_dengue_dataset_by_division.csv"}
    names.update(
        {
            f"nasa_{d.lower()}_daily.csv": f"Fetched%20Datasets/nasa_{d.lower()}_daily.csv"
            for d in DIVISIONS
        }
    )
    for local, remote in names.items():
        dest = raw / local
        if not dest.exists():
            with urllib.request.urlopen(BASE + remote, timeout=60) as response:
                dest.write_bytes(response.read())


def load_panel(root: Path) -> tuple[list[Series], pd.DataFrame]:
    raw = root / "data/raw"
    frame = pd.read_csv(raw / "panel.csv")
    frame["date"] = pd.to_datetime(frame["year_month"])
    if (
        set(frame.division) != set(DIVISIONS)
        or frame.duplicated(["division", "date"]).any()
    ):
        raise ValueError("Expected eight divisions with unique monthly rows")
    schedule = pd.read_csv(root / "data/serotype_schedule_v0_5.csv")
    schedule.index = pd.to_datetime(
        {"year": schedule.year, "month": schedule.month, "day": 1}
    )
    out, qa = [], []
    for division in DIVISIONS:
        part = frame[frame.division == division].sort_values("date")
        dates = pd.DatetimeIndex(part.date)
        if not dates.equals(pd.date_range("2022-01-01", "2025-10-01", freq="MS")):
            raise ValueError("Unexpected panel dates")
        climate = part.iloc[:, [3, 6, 5, 8]].to_numpy(dtype=float)
        daily = pd.read_csv(
            raw / f"nasa_{division.lower()}_daily.csv", parse_dates=["date"]
        )
        daily = daily.set_index("date").sort_index()
        rain = daily["Rainfall (mm) RA"]
        mean = rain.resample("MS").mean().reindex(dates).to_numpy()
        count = rain.resample("MS").count().reindex(dates).to_numpy()
        if not np.array_equal(count, dates.days_in_month.to_numpy()):
            raise ValueError(f"Incomplete daily precipitation: {division}")
        if not np.allclose(mean, climate[:, 1], atol=1e-8):
            raise ValueError(f"Monthly rainfall is not verified daily mean: {division}")
        climate[:, 1] = rain.resample("MS").sum().reindex(dates).to_numpy()
        cases = part.Patients.to_numpy(dtype=float)
        if (
            not np.isfinite(climate).all()
            or (climate[:, 1] < 0).any()
            or (cases < 0).any()
        ):
            raise ValueError("Invalid inputs")
        shares = schedule.reindex(dates)[["DENV1", "DENV2", "DENV3", "DENV4"]].to_numpy(
            dtype=float
        )
        if not np.isfinite(shares).all() or not np.allclose(shares.sum(axis=1), 1):
            raise ValueError("Missing or invalid serotype shares")
        out.append(Series(division, dates, cases, climate, shares))
        qa.append(
            {
                "division": division,
                "n_months": len(dates),
                "rainfall_input": "verified mean daily mm",
                "rainfall_kernel": "sum daily mm/month",
                "max_monthly_rain": float(climate[:, 1].max()),
                "source_status": "four model inputs matched NASA POWER city-point series; division representation and admission provenance unresolved",
            }
        )
    return out, pd.DataFrame(qa)


def load_national(root: Path, include_2026: bool = False) -> Series:
    frame = pd.read_csv(root / "data/dengue_monthly_bangladesh_2019_2025_vetted.csv")
    if include_2026:
        frame = pd.concat(
            [frame, pd.read_csv(root / "data/dengue_2026_jan_aug_holdout.csv")],
            ignore_index=True,
        )
    dates = pd.DatetimeIndex(
        pd.to_datetime({"year": frame.year, "month": frame.month_num, "day": 1})
    )
    return Series(
        "National",
        dates,
        frame.admitted_cases.to_numpy(dtype=float),
        np.zeros((len(frame), 4)),
        np.zeros((len(frame), 4)),
    )
