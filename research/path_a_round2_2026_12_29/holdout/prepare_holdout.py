"""Reconstruct 2022-2026 monthly division admissions and ERA5 weather from Mendeley V1."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROUND2 = HERE.parent
ROOT = ROUND2.parents[1]
SRC = str((ROOT / "src").resolve())
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from climate_mechanism import temperature_vectorial_kernel as thermal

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
# Official Rajshahi printed cumulative subtotals for July-August 2023 (district sums +9).
RAJSHAHI_PRINTED = {"2023-07": 1056, "2023-08": 4163}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_upstream_mendeley(raw_dir: Path) -> None:
    """Check raw Mendeley V1 CSVs against pinned SHA-256 digests in hashes.json."""
    hashes = json.loads((HERE / "hashes.json").read_text(encoding="utf8"))
    for name, expected in hashes["upstream_mendeley_v1"].items():
        path = raw_dir / name
        if not path.is_file():
            raise FileNotFoundError(
                f"Missing Mendeley V1 file: {path}. Download doi:10.17632/xmkrm5mpjt.1."
            )
        if _sha256(path) != expected:
            raise ValueError(f"Upstream Mendeley V1 SHA-256 mismatch: {name}")


def reconstruct_admissions(
    div_daily: pd.DataFrame, nat_daily: pd.DataFrame, end_month: str = "2026-11"
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build monthly division admissions and verify exact national reconciliation."""
    d = div_daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d[d["date"] <= "2026-12-03"].copy()
    d["month"] = d["date"].dt.strftime("%Y-%m")
    d["year"] = d["date"].dt.year

    # Monthly cumulative month-end values per division (latest report in each month).
    month_end = (
        d.sort_values("date")
        .groupby(["month", "division"], as_index=False)
        .last()[["month", "year", "division", "cumulative_cases"]]
    )
    # Handle 29-31 July 2024 forward reconstruction using daily division counts.
    jul28 = d[d["date"] == "2024-07-28"].set_index("division")["cumulative_cases"]
    jul29_31 = (
        d[(d["date"] >= "2024-07-29") & (d["date"] <= "2024-07-31")]
        .groupby("division")["daily_cases"]
        .sum()
    )
    for div in DIVISIONS:
        if div in jul28.index and div in jul29_31.index:
            mask = (month_end["month"] == "2024-07") & (month_end["division"] == div)
            month_end.loc[mask, "cumulative_cases"] = float(jul28[div] + jul29_31[div])

    # Apply printed Rajshahi subtotals for July-August 2023.
    for m_str, val in RAJSHAHI_PRINTED.items():
        mask = (month_end["month"] == m_str) & (month_end["division"] == "Rajshahi")
        month_end.loc[mask, "cumulative_cases"] = float(val)

    month_end = month_end[month_end["month"] <= end_month].sort_values(
        ["division", "month"]
    )
    month_end["prev_cum"] = month_end.groupby(["division", "year"])[
        "cumulative_cases"
    ].shift(1)
    month_end["admissions"] = np.where(
        month_end["prev_cum"].isna(),
        month_end["cumulative_cases"],
        month_end["cumulative_cases"] - month_end["prev_cum"],
    ).astype(int)

    if (month_end["admissions"] < 0).any():
        raise ValueError("Negative monthly increment detected in admissions panel.")

    # Reconcile division sums against national month-end cumulative increments.
    n = nat_daily.copy()
    n["date"] = pd.to_datetime(n["date"])
    n["month"] = n["date"].dt.strftime("%Y-%m")
    n["year"] = n["date"].dt.year
    n_end = (
        n[n["month"] <= end_month]
        .sort_values("date")
        .groupby("month", as_index=False)
        .last()[["month", "year", "cumulative_cases"]]
    )
    n_end["prev"] = n_end.groupby("year")["cumulative_cases"].shift(1)
    n_end["national_admissions"] = np.where(
        n_end["prev"].isna(),
        n_end["cumulative_cases"],
        n_end["cumulative_cases"] - n_end["prev"],
    ).astype(int)

    div_sums = month_end.groupby("month", as_index=False).agg(
        division_sum=("admissions", "sum")
    )
    recon = div_sums.merge(
        n_end[["month", "national_admissions"]], on="month", validate="one_to_one"
    )
    recon["diff"] = recon["division_sum"] - recon["national_admissions"]
    if not recon["diff"].eq(0).all():
        bad = recon[recon["diff"] != 0]
        raise ValueError(f"Division/national reconciliation failed:\n{bad}")

    admissions = month_end[["month", "division", "admissions"]].sort_values(
        ["month", "division"]
    )
    return admissions.reset_index(drop=True), recon


def reconstruct_era5(
    weather_daily: pd.DataFrame, coords: pd.DataFrame, end_month: str = "2026-11"
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build division-average and headquarters monthly ERA5 weather panels."""
    w = weather_daily.copy()
    w["date"] = pd.to_datetime(w["date"])
    w = w[(w["date"] >= "2022-01-01") & (w["date"] <= f"{end_month}-30")].copy()
    w = w[w["district"] != "Dhaka City"].copy()
    w["month"] = w["date"].dt.strftime("%Y-%m")
    w["dtr_c"] = w["temp_max"] - w["temp_min"]
    w["wind_ms"] = w["wind_speed_max"] / 3.6

    # Division-mean daily series, then monthly aggregates and daily-mean thermal kernel.
    daily_div = w.groupby(["date", "month", "division"], as_index=False).agg(
        temperature_c=("temp_mean", "mean"),
        rain_mm=("precipitation", "mean"),
        humidity_percent=("humidity", "mean"),
        wind_ms=("wind_ms", "mean"),
        dtr_c=("dtr_c", "mean"),
    )
    daily_div["daily_k"] = daily_div["temperature_c"].map(thermal)
    monthly_all = daily_div.groupby(["month", "division"], as_index=False).agg(
        temperature_c=("temperature_c", "mean"),
        rain_mm=("rain_mm", "sum"),
        humidity_percent=("humidity_percent", "mean"),
        wind_ms=("wind_ms", "mean"),
        daily_mean_kernel=("daily_k", "mean"),
        dtr_c=("dtr_c", "mean"),
    )

    hq_districts = set(DIVISIONS)
    hq = w[w["district"].isin(hq_districts)].copy()
    hq["daily_k"] = hq["temp_mean"].map(thermal)
    monthly_hq = hq.groupby(["month", "division"], as_index=False).agg(
        temperature_c=("temp_mean", "mean"),
        rain_mm=("precipitation", "sum"),
        humidity_percent=("humidity", "mean"),
        wind_ms=("wind_ms", "mean"),
        daily_mean_kernel=("daily_k", "mean"),
        dtr_c=("dtr_c", "mean"),
    )
    _ = coords  # Validated upstream via hashes.json
    return (
        monthly_all.sort_values(["month", "division"]).reset_index(drop=True),
        monthly_hq.sort_values(["month", "division"]).reset_index(drop=True),
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reconstruct and verify 2022-2026 holdout inputs from Mendeley V1 daily CSVs."
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        required=True,
        help="Directory containing Mendeley V1 CSVs (doi:10.17632/xmkrm5mpjt.1).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=HERE,
        help="Output directory for prepared monthly holdout CSVs.",
    )
    args = parser.parse_args()

    verify_upstream_mendeley(args.raw_dir)
    div_daily = pd.read_csv(args.raw_dir / "dengue_division_daily.csv")
    nat_daily = pd.read_csv(args.raw_dir / "dengue_national_daily.csv")
    wx_daily = pd.read_csv(args.raw_dir / "weather_district_daily.csv")
    coords = pd.read_csv(args.raw_dir / "district_coordinates.csv")

    admissions, recon = reconstruct_admissions(div_daily, nat_daily)
    era5_all, era5_hq = reconstruct_era5(wx_daily, coords)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    admissions.to_csv(
        args.out_dir / "admissions_2022_2026.csv", index=False, lineterminator="\n"
    )
    era5_all.to_csv(
        args.out_dir / "era5_monthly_2022_2026.csv", index=False, lineterminator="\n"
    )
    era5_hq.to_csv(
        args.out_dir / "era5_headquarters_2022_2026.csv",
        index=False,
        lineterminator="\n",
    )
    print(
        f"Reconstructed {len(admissions)} division-months across {len(recon)} months "
        f"(max national discrepancy = {recon['diff'].abs().max()})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
