"""Date-bounded division reconstruction and sensitivity, separate from frozen files."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from dengue.data import DIVISIONS, Series, load_panel, sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REVIEW = HERE.parent / "review_2026_12_28"
MONTHS = pd.date_range("2022-01-01", "2025-10-01", freq="MS")


def read_daily() -> pd.DataFrame:
    inputs = REVIEW / "inputs"
    for file, meta in json.loads((inputs / "sources.json").read_text()).items():
        if sha256(inputs / file) != meta["subset_sha256"]:
            raise ValueError(f"Unrecognized source {file}")
    df = pd.read_csv(inputs / "dengue_division_daily.csv", parse_dates=["date"])
    df = df[(df.division != "Dhaka") | df.includes_dhaka_city].copy()
    if df.duplicated(["date", "division"]).any() or set(df.division) != set(DIVISIONS):
        raise ValueError("Invalid date and division keys")
    return df


def build_counts(d: pd.DataFrame, *, reverse: bool = False) -> pd.DataFrame:
    y = d.pivot(index="date", columns="division", values="cum_admitted").sort_index()
    f = d.pivot(index="date", columns="division", values="new_total_24h")
    # Published Rajshahi cumulative subtotals, 31 July p. 5 and 31 August p. 9.
    for dt, raw, printed in [("2023-07-31", 1065, 1056), ("2023-08-31", 4172, 4163)]:
        if y.at[pd.Timestamp(dt), "Rajshahi"] != raw:
            raise ValueError("Unexpected subtotal")
        y.at[pd.Timestamp(dt), "Rajshahi"] = printed
    # The three summaries contain only new admissions by division.
    if reverse:
        boundary = y.loc["2024-08-01"] - f.loc["2024-08-01"]
    else:
        changes = f.loc["2024-07-29":"2024-07-31"]
        if len(changes) != 3 or changes.isna().any().any():
            raise ValueError("Incomplete daily summaries")
        boundary = y.loc["2024-07-28"] + changes.sum()
    if boundary.isna().any() or boundary.sum() != 6320:
        raise ValueError("July reconstruction does not reconcile")
    ends = y.reindex(MONTHS + pd.offsets.MonthEnd(0)).copy()
    ends.index = MONTHS
    ends.loc["2024-07-01"] = boundary
    national = pd.read_csv(
        REVIEW / "inputs/dengue_national_daily.csv", parse_dates=["date"]
    ).set_index("date")
    printed_ytd = national.loc[MONTHS + pd.offsets.MonthEnd(0), "printed_cum_admitted"]
    if ends.isna().any().any() or not np.array_equal(
        ends.sum(axis=1).to_numpy(), printed_ytd.to_numpy()
    ):
        raise ValueError("Division totals differ from printed month ends")
    cases = ends.diff()
    cases.loc[MONTHS.month == 1] = ends.loc[MONTHS.month == 1]
    if (cases < 0).any().any() or (cases % 1 != 0).any().any():
        raise ValueError("Invalid increments")
    return cases.astype(int)


def series_for(counts: pd.DataFrame | None = None) -> list[Series]:
    base, _ = load_panel(ROOT)
    if counts is None:
        return base
    if not counts.index.equals(MONTHS) or set(counts) != set(DIVISIONS):
        raise ValueError("Unexpected index")
    return [replace(s, cases=counts[s.division].to_numpy(dtype=float)) for s in base]
