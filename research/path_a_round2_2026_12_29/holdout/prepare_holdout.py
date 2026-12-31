"""Reconstruct 2022-2026 monthly division admissions and ERA5 weather from Mendeley V1."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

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

DIV_REQUIRED_COLS = frozenset(
    {"date", "division", "includes_dhaka_city", "new_total_24h", "cum_admitted"}
)
NAT_REQUIRED_COLS = frozenset({"date", "printed_cum_admitted"})
WX_REQUIRED_COLS = frozenset(
    {
        "date",
        "region",
        "division",
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "relative_humidity_2m_mean",
        "precipitation_sum",
        "wind_speed_10m_max",
    }
)
COORD_REQUIRED_COLS = frozenset({"region", "division", "latitude", "longitude"})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_columns(df: pd.DataFrame, required: frozenset[str], label: str) -> None:
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"{label} missing required columns: {missing}")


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
    """Build monthly division admissions and verify exact national reconciliation.

    Uses the Mendeley V1 schema:
      - ``dengue_division_daily.csv``: ``date``, ``division``, ``includes_dhaka_city``,
        ``new_total_24h``, ``cum_admitted`` (retaining only the city-inclusive Dhaka series)
      - ``dengue_national_daily.csv``: ``date``, ``printed_cum_admitted``
    """
    _require_columns(div_daily, DIV_REQUIRED_COLS, "dengue_division_daily.csv")
    _require_columns(nat_daily, NAT_REQUIRED_COLS, "dengue_national_daily.csv")

    d = div_daily.copy()
    # Retain all non-Dhaka divisions plus the Dhaka series that includes Dhaka City.
    is_city_inclusive = d["includes_dhaka_city"].astype(str).str.lower() == "true"
    d = d[(d["division"] != "Dhaka") | is_city_inclusive].copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d[d["date"] <= "2026-12-03"].copy()
    if d.duplicated(["date", "division"]).any():
        raise ValueError(
            "Duplicate (date, division) rows after filtering Dhaka city-inclusive series."
        )
    d["month"] = d["date"].dt.strftime("%Y-%m")
    d["year"] = d["date"].dt.year

    # Monthly cumulative month-end values per division (latest report in each month).
    month_end = (
        d.sort_values("date")
        .groupby(["month", "division"], as_index=False)
        .last()[["month", "year", "division", "cum_admitted"]]
    )
    month_end["cum_admitted"] = month_end["cum_admitted"].astype(float)

    # Forward reconstruction for 29-31 July 2024 using daily division counts.
    jul28 = d[d["date"] == "2024-07-28"].set_index("division")["cum_admitted"]
    jul29_31 = (
        d[(d["date"] >= "2024-07-29") & (d["date"] <= "2024-07-31")]
        .groupby("division")["new_total_24h"]
        .sum()
    )
    for div in DIVISIONS:
        if div in jul28.index and div in jul29_31.index:
            mask = (month_end["month"] == "2024-07") & (month_end["division"] == div)
            month_end.loc[mask, "cum_admitted"] = float(jul28[div] + jul29_31[div])

    # Apply printed Rajshahi subtotals for July-August 2023.
    for m_str, val in RAJSHAHI_PRINTED.items():
        mask = (month_end["month"] == m_str) & (month_end["division"] == "Rajshahi")
        if mask.any():
            month_end.loc[mask, "cum_admitted"] = float(val)

    month_end = month_end[month_end["month"] <= end_month].sort_values(
        ["division", "month"]
    )
    month_end["prev_cum"] = month_end.groupby(["division", "year"])[
        "cum_admitted"
    ].shift(1)
    month_end["admissions"] = np.where(
        month_end["prev_cum"].isna(),
        month_end["cum_admitted"],
        month_end["cum_admitted"] - month_end["prev_cum"],
    ).astype(int)

    if (month_end["admissions"] < 0).any():
        raise ValueError("Negative monthly increment detected in admissions panel.")

    # Reconcile division sums against national month-end printed cumulative increments.
    n = nat_daily.copy()
    n["date"] = pd.to_datetime(n["date"])
    n["month"] = n["date"].dt.strftime("%Y-%m")
    n["year"] = n["date"].dt.year
    n_end = (
        n[n["month"] <= end_month]
        .sort_values("date")
        .groupby("month", as_index=False)
        .last()[["month", "year", "printed_cum_admitted"]]
    )
    n_end["prev"] = n_end.groupby("year")["printed_cum_admitted"].shift(1)
    n_end["national_admissions"] = np.where(
        n_end["prev"].isna(),
        n_end["printed_cum_admitted"],
        n_end["printed_cum_admitted"] - n_end["prev"],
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
    """Build division-average and headquarters monthly ERA5 weather panels.

    Uses the Mendeley V1 Open-Meteo ERA5 schema (``region``, ``division``,
    ``temperature_2m_max``, ``temperature_2m_min``, ``temperature_2m_mean``,
    ``relative_humidity_2m_mean``, ``precipitation_sum``, ``wind_speed_10m_max``),
    deduplicating ``Dhaka City`` so all 64 districts enter with equal weight.
    """
    _require_columns(weather_daily, WX_REQUIRED_COLS, "weather_district_daily.csv")
    _require_columns(coords, COORD_REQUIRED_COLS, "district_coordinates.csv")

    w = weather_daily.copy()
    w["date"] = pd.to_datetime(w["date"])
    end_ts = pd.Period(end_month, freq="M").end_time.normalize()
    w = w[(w["date"] >= "2022-01-01") & (w["date"] <= end_ts)].copy()
    w = w[w["region"] != "Dhaka City"].copy()
    w["month"] = w["date"].dt.strftime("%Y-%m")
    w["dtr_c"] = w["temperature_2m_max"] - w["temperature_2m_min"]
    w["wind_ms"] = w["wind_speed_10m_max"] / 3.6

    # Division-mean daily series, then monthly aggregates and daily-mean thermal kernel.
    daily_div = w.groupby(["division", "month", "date"], as_index=False).agg(
        temperature_c=("temperature_2m_mean", "mean"),
        rain_mm=("precipitation_sum", "mean"),
        humidity_percent=("relative_humidity_2m_mean", "mean"),
        wind_ms=("wind_ms", "mean"),
        dtr_c=("dtr_c", "mean"),
    )
    daily_div["daily_mean_kernel"] = daily_div["temperature_c"].map(thermal)
    monthly_all = (
        daily_div.groupby(["division", "month"], as_index=False)
        .agg(
            temperature_c=("temperature_c", "mean"),
            rain_mm=("rain_mm", "sum"),
            humidity_percent=("humidity_percent", "mean"),
            wind_ms=("wind_ms", "mean"),
            daily_mean_kernel=("daily_mean_kernel", "mean"),
            dtr_c=("dtr_c", "mean"),
        )
        .sort_values(["division", "month"])
        .reset_index(drop=True)
    )

    hq_regions = set(DIVISIONS)
    hq = w[w["region"].isin(hq_regions)].copy()
    hq["daily_mean_kernel"] = hq["temperature_2m_mean"].map(thermal)
    monthly_hq = (
        hq.groupby(["division", "month"], as_index=False)
        .agg(
            temperature_c=("temperature_2m_mean", "mean"),
            rain_mm=("precipitation_sum", "sum"),
            humidity_percent=("relative_humidity_2m_mean", "mean"),
            wind_ms=("wind_ms", "mean"),
            daily_mean_kernel=("daily_mean_kernel", "mean"),
            dtr_c=("dtr_c", "mean"),
        )
        .sort_values(["division", "month"])
        .reset_index(drop=True)
    )
    return monthly_all, monthly_hq


def rebuild_from_raw(
    raw_dir: Path,
    out_dir: Path,
    end_month: str = "2026-11",
    verify_hashes: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Reconstruct all three monthly holdout CSVs atomically via a scratch directory."""
    if verify_hashes:
        verify_upstream_mendeley(raw_dir)
    div_daily = pd.read_csv(raw_dir / "dengue_division_daily.csv")
    nat_daily = pd.read_csv(raw_dir / "dengue_national_daily.csv")
    wx_daily = pd.read_csv(raw_dir / "weather_district_daily.csv")
    coords = pd.read_csv(raw_dir / "district_coordinates.csv")

    admissions, recon = reconstruct_admissions(
        div_daily, nat_daily, end_month=end_month
    )
    era5_all, era5_hq = reconstruct_era5(wx_daily, coords, end_month=end_month)

    # Write into a scratch directory first so a failed run never overwrites out_dir.
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        adm_tmp = scratch / "admissions_2022_2026.csv"
        all_tmp = scratch / "era5_monthly_2022_2026.csv"
        hq_tmp = scratch / "era5_headquarters_2022_2026.csv"

        admissions.to_csv(adm_tmp, index=False, lineterminator="\n")
        era5_all.to_csv(all_tmp, index=False, float_format="%.12g", lineterminator="\n")
        era5_hq.to_csv(hq_tmp, index=False, float_format="%.12g", lineterminator="\n")

        out_dir.mkdir(parents=True, exist_ok=True)
        for src in (adm_tmp, all_tmp, hq_tmp):
            shutil.copy2(src, out_dir / src.name)

    return admissions, recon, era5_all, era5_hq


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
        required=True,
        help="Output directory for prepared monthly holdout CSVs (use a scratch directory to avoid overwriting committed inputs).",
    )
    args = parser.parse_args()

    admissions, recon, _, _ = rebuild_from_raw(args.raw_dir, args.out_dir)
    print(
        f"Reconstructed {len(admissions)} division-months across {len(recon)} months "
        f"(max national discrepancy = {recon['diff'].abs().max()})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
