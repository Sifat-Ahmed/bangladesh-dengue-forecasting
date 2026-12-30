"""Audit upstream daily admissions without changing frozen model inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .data import DIVISIONS


def aggregate_daily(frame: pd.DataFrame) -> pd.DataFrame:
    """Require a complete declared panel; missing days are never treated as zero."""
    frame = frame.copy()
    frame["date"] = pd.to_datetime(frame.date, format="%m/%d/%Y", errors="raise")
    if set(frame.division) != set(DIVISIONS):
        raise ValueError("Expected eight divisions")
    if frame.duplicated(["division", "date"]).any():
        raise ValueError("Duplicate division-day observations")
    patients = frame.Patients.to_numpy(dtype=float)
    if (
        not np.isfinite(patients).all()
        or (patients < 0).any()
        or not np.equal(patients, np.floor(patients)).all()
    ):
        raise ValueError("Patients must be finite nonnegative integer counts")
    expected = pd.date_range("2022-01-01", "2025-10-31", freq="D")
    for division in DIVISIONS:
        dates = pd.DatetimeIndex(
            frame.loc[frame.division == division, "date"].sort_values()
        )
        if not dates.equals(expected):
            raise ValueError(f"Missing or unexpected dates: {division}")
    frame["month"] = frame.date.dt.to_period("M").dt.to_timestamp()
    return (
        frame.groupby(["division", "month"])
        .Patients.agg(daily_sum="sum", n_days="count")
        .reset_index()
    )


def audit(root: Path) -> None:
    out = root / "research/admissions_audit"
    lock = json.loads(
        (root / "config/admissions_audit_hashes.json").read_text(encoding="utf-8")
    )
    for relative, digest in lock.items():
        if hashlib.sha256((root / relative).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Source hash mismatch: {relative}")
    daily = pd.read_csv(out / "upstream_daily.csv")
    monthly = aggregate_daily(daily)
    panel = pd.read_csv(root / "data/raw/panel.csv")
    panel["month"] = pd.to_datetime(panel.year_month)
    comparison = monthly.merge(
        panel[["division", "month", "Patients"]],
        on=["division", "month"],
        validate="one_to_one",
    )
    if len(comparison) != 368:
        raise ValueError("Incomplete monthly reconciliation")
    comparison["difference"] = comparison.daily_sum - comparison.Patients
    comparison.to_csv(out / "daily_panel_reconciliation.csv", index=False)
    national = pd.read_csv(root / "data/dengue_monthly_bangladesh_2019_2025_vetted.csv")
    national["month"] = pd.to_datetime(
        {"year": national.year, "month": national.month_num, "day": 1}
    )
    priority = (
        monthly.groupby("month")
        .daily_sum.sum()
        .rename("panel_admissions")
        .to_frame()
        .join(national.set_index("month").admitted_cases.rename("national_admissions"))
    )
    priority["difference"] = priority.panel_admissions - priority.national_admissions
    priority["absolute_difference"] = priority.difference.abs()
    priority = priority.sort_values(
        ["absolute_difference", "month"], ascending=[False, True]
    )
    priority.to_csv(out / "discrepancy_priorities.csv")
    summary = {
        "upstream_rows": len(daily),
        "days_per_division": 1400,
        "division_months": len(comparison),
        "all_monthly_aggregates_match": bool(comparison.difference.eq(0).all()),
        "months_disagreeing_with_national": int(priority.difference.ne(0).sum()),
        "earlier_panel_added": False,
        "interpretation": "Differences predate monthly aggregation; original bulletin extraction and geography definitions remain unverified",
    }
    (out / "audit_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    audit(args.root.resolve())


if __name__ == "__main__":
    main()
