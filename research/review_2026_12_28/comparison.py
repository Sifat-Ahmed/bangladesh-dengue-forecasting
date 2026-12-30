"""Offline source comparison for the December 2026 review. Uses the frozen model API."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pandas as pd

from dengue.data import Series, load_panel
from dengue.experiments import FAMILIES
from dengue.fitting import Spec, fit, metrics, predict

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = HERE / "inputs"


def increments(ytd: pd.Series) -> pd.Series:
    """Use only consecutive month ends. Reset at January, propagate missing values."""
    expected = pd.date_range(ytd.index.min(), ytd.index.max(), freq="ME")
    if not ytd.index.equals(expected):
        raise ValueError(
            "Need one entry per calendar month end, including missing values"
        )
    result = ytd.where(expected.month == 1, ytd.diff())
    result.index = expected.to_period("M")
    return result


def city_inclusive(frame: pd.DataFrame) -> pd.DataFrame:
    return frame[(frame.division != "Dhaka") | frame.includes_dhaka_city]


def read_sources() -> tuple[pd.DataFrame, pd.DataFrame]:
    registry = json.loads((INPUTS / "sources.json").read_text(encoding="utf8"))
    for name, meta in registry.items():
        if (
            hashlib.sha256((INPUTS / name).read_bytes()).hexdigest()
            != meta["subset_sha256"]
        ):
            raise ValueError(f"Input changed: {name}")
    national = pd.read_csv(
        INPUTS / "dengue_national_daily.csv", parse_dates=["date"]
    ).set_index("date")
    division = city_inclusive(
        pd.read_csv(INPUTS / "dengue_division_daily.csv", parse_dates=["date"])
    )
    if not national.index.equals(pd.date_range("2022-01-01", "2026-08-31")):
        raise ValueError("Unexpected national dates")
    return national, division


def national_check(out: Path, national: pd.DataFrame, current: pd.DataFrame) -> None:
    reference = pd.concat(
        [
            pd.read_csv(ROOT / "data" / name)
            for name in (
                "dengue_monthly_bangladesh_2019_2025_vetted.csv",
                "dengue_2026_jan_aug_holdout.csv",
            )
        ]
    )
    reference.index = pd.PeriodIndex(
        pd.to_datetime(
            {"year": reference.year, "month": reference.month_num, "day": 1}
        ),
        freq="M",
    )
    ends = national.loc[pd.DatetimeIndex(national.index).is_month_end]
    months = increments(ends.printed_cum_admitted).to_frame("from_printed_ytd")
    months["local_national"] = reference.admitted_cases
    months["local_panel"] = current.sum(axis=1)
    months["printed_ytd"] = ends.printed_cum_admitted.to_numpy()
    months["local_minus_month_end"] = months.local_national - months.from_printed_ytd
    result = months.astype("Int64")
    result["end_report_flag"] = ends.qc_flag.to_numpy()
    result.to_csv(out / "national_check.csv", index_label="month")


def long_series(wide: pd.DataFrame, name: str) -> pd.Series:
    stacked = wide.stack()
    if not isinstance(stacked, pd.Series):
        raise TypeError("Expected a single division level")
    return stacked.rename(name)


def division_check(
    out: Path, division: pd.DataFrame, current: pd.DataFrame
) -> pd.DataFrame:
    original = pd.read_csv(ROOT / "research/admissions_audit/upstream_daily.csv")
    original["date"] = pd.to_datetime(original.date, format="%m/%d/%Y")
    upstream = original.pivot(index="date", columns="division", values="Patients")
    flows = division.pivot(index="date", columns="division", values="new_total_24h")
    if not (
        flows.index.equals(pd.date_range("2022-01-01", "2025-10-31"))
        and flows.index.equals(upstream.index)
        and flows.columns.equals(current.columns)
        and flows.columns.equals(upstream.columns)
    ):
        raise ValueError("Daily keys do not match the eight divisions")
    daily = pd.concat(
        [long_series(upstream, "original"), long_series(flows, "external")], axis=1
    )
    daily = daily.join(
        division.set_index(["date", "division"])[["qc_flag"]], validate="one_to_one"
    )
    daily["external_minus_original"] = daily.external - daily.original
    daily.loc[daily.external_minus_original.abs() > 0].sort_values(
        "external_minus_original", key=lambda x: x.abs(), ascending=False
    ).to_csv(out / "daily_differences.csv", float_format="%.0f")
    sums = flows.resample("ME").sum().where(~flows.isna().resample("ME").max())
    sums.index = pd.DatetimeIndex(sums.index).to_period("M")
    ytd = division.pivot(index="date", columns="division", values="cum_admitted")
    candidate = ytd.loc[pd.DatetimeIndex(ytd.index).is_month_end].apply(increments)
    checks = pd.concat(
        [
            long_series(current, "original"),
            long_series(candidate, "from_division_ytd"),
            long_series(sums, "complete_daily_sum"),
            long_series(flows.resample("MS").count().to_period("M"), "observed_days"),
        ],
        axis=1,
    )
    checks.index.names = ["month", "division"]
    checks.astype("Int64").to_csv(out / "division_check.csv")
    return candidate


def paired(panel: list[Series], counts: pd.DataFrame, source: str) -> pd.DataFrame:
    """Replace training, initialization and target counts together for a 2023 replay."""
    months = pd.period_range("2022-01", "2023-12", freq="M")
    values = counts.loc[months]
    if values.isna().any().any() or (values < 0).any().any():
        raise ValueError("Missing or negative 2022–23 count")
    sample = [
        replace(
            s,
            dates=s.dates[:24],
            climate=s.climate[:24],
            shares=s.shares[:24],
            cases=values[s.division].to_numpy(float),
        )
        for s in panel
    ]
    results = []
    for family in FAMILIES:
        for test in sample:
            train = [s for s in sample if s.division != test.division]
            errors = []
            for suffix in ("", "_switch"):
                model = fit(train, "2023-12-01", Spec(family + suffix))
                forecast = predict(model, [test], "2023-01-01", "2023-12-01")
                errors.append(metrics(forecast)["log_rmse"])
            results.append(
                (source, family, test.division, *errors, errors[1] - errors[0])
            )
    return pd.DataFrame(
        results, columns=["source", "family", "fold", "base", "switch", "delta"]
    )


def run(out: Path) -> None:
    out.mkdir(exist_ok=True)
    national, division = read_sources()
    panel, _ = load_panel(ROOT)
    current = pd.DataFrame(
        {s.division: s.cases for s in panel}, index=panel[0].dates.to_period("M")
    )
    current.columns.name = "division"
    national_check(out, national, current)
    candidate = division_check(out, division, current)
    # Only two conflicting division totals affect the 2022–23 comparison.
    # DGHS 31 July 2023 p.5 and 31 August 2023 p.9, Rajshahi subtotal rows.
    printed = division.copy()
    for date, row_sum, subtotal in [
        ("2023-07-31", 1065, 1056),
        ("2023-08-31", 4172, 4163),
    ]:
        mask = (printed["date"] == pd.Timestamp(date)) & (
            printed["division"] == "Rajshahi"
        )
        if printed.loc[mask, "cum_admitted"].tolist() != [row_sum]:
            raise ValueError("Unexpected Rajshahi district sum")
        printed.loc[mask, "cum_admitted"] = subtotal
    daily = printed.pivot(index="date", columns="division", values="cum_admitted")
    sub = (
        daily.loc[pd.DatetimeIndex(daily.index).is_month_end]
        .apply(increments)
        .iloc[:24]
    )
    amounts = national.loc[
        pd.DatetimeIndex(national.index).is_month_end, "printed_cum_admitted"
    ]
    if not (sub.sum(axis=1) == increments(amounts).iloc[:24]).all():
        raise ValueError(
            "Monthly totals do not reconcile in the printed subtotal sensitivity"
        )
    scores = pd.concat(
        [
            paired(panel, current, "original"),
            paired(panel, candidate, "month_end"),
            paired(panel, sub, "printed_subtotals"),
        ],
        ignore_index=True,
    )
    scores.to_csv(out / "paired_folds.csv", index=False, float_format="%.12g")
    summary = scores.groupby(["source", "family"]).delta.agg(
        mean="mean", sd="std", divisions_improved=lambda s: (s < 0).sum(), n="size"
    )
    summary.to_csv(out / "summary.csv", float_format="%.12g")


if __name__ == "__main__":
    run(HERE)
