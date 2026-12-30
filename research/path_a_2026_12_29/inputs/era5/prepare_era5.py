"""Rebuild two weather-only panels from four checksum-pinned Mendeley V1 files."""

import csv
import hashlib
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from climate_mechanism import temperature_vectorial_kernel

HERE = Path(__file__).resolve().parent
WEATHER = [
    "temperature_2m_mean",
    "temperature_2m_min",
    "temperature_2m_max",
    "precipitation_sum",
    "relative_humidity_2m_mean",
    "wind_speed_10m_max",
]


def read_source(
    directory: Path | None, name: str, url: str, size: int, sha256: str
) -> bytes:
    """Read a local copy or retrieve the corresponding public file into memory."""
    if directory is None:
        with requests.get(url, timeout=90) as response:
            response.raise_for_status()
            raw = response.content
    else:
        raw = (directory / name).read_bytes()
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"Size or SHA-256 mismatch for {name}")
    return raw


def monthly(frame: pd.DataFrame, *, headquarters: bool = False) -> pd.DataFrame:
    """Give each district equal weight within its division or use just the namesake."""
    df = frame.loc[frame.region != "Dhaka City"].copy()
    if headquarters:
        df = df.loc[df.region == df.division].copy()
    df["date"] = pd.to_datetime(df.date, format="%Y-%m-%d")
    first = df.date.min().replace(day=1)
    last = df.date.max() + pd.offsets.MonthEnd(0)
    if (
        df.duplicated(["region", "date"]).any()
        or df[["division", "region", "date"]].isna().any().any()
        or not df.groupby(["division", "region"])
        .size()
        .eq((last - first).days + 1)
        .all()
        or not np.isfinite(df[WEATHER].to_numpy(dtype=float)).all()
    ):
        raise ValueError(
            "Expected each district exactly once per day for complete months"
        )
    if (
        (df.precipitation_sum < 0)
        | (df.wind_speed_10m_max < 0)
        | ~df.relative_humidity_2m_mean.between(0, 100)
        | ~df.temperature_2m_mean.between(df.temperature_2m_min, df.temperature_2m_max)
    ).any():
        raise ValueError("Invalid daily weather")
    df["dtr_c"] = df.temperature_2m_max - df.temperature_2m_min
    daily = df.groupby(["division", "date"], as_index=False)[[*WEATHER, "dtr_c"]].mean()
    daily["kernel"] = daily.temperature_2m_mean.map(temperature_vectorial_kernel)
    daily["month"] = daily.date.dt.strftime("%Y-%m")
    daily["wind_ms"] = daily.wind_speed_10m_max / 3.6
    return daily.groupby(["division", "month"], as_index=False).agg(
        temperature_c=("temperature_2m_mean", "mean"),
        rain_mm=("precipitation_sum", "sum"),
        humidity_percent=("relative_humidity_2m_mean", "mean"),
        wind_ms=("wind_ms", "mean"),
        daily_mean_kernel=("kernel", "mean"),
        dtr_c=("dtr_c", "mean"),
    )


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-dir",
        type=Path,
        help="Optional directory of the original four source files",
    )
    args = parser.parse_args()
    with (HERE / "sources.csv").open(encoding="utf-8", newline="") as stream:
        raw = {
            row["filename"]: read_source(
                args.source_dir,
                row["filename"],
                row["url"],
                int(row["bytes"]),
                row["sha256"],
            )
            for row in csv.DictReader(stream)
        }
    climate = pd.read_csv(BytesIO(raw["weather_district_daily.csv"]))
    df = climate.loc[climate.date.between("2022-01-01", "2025-10-31")]
    coords = pd.read_csv(BytesIO(raw["district_coordinates.csv"]))
    grid = df[["division", "region", "grid_lat", "grid_lon"]].drop_duplicates()
    sites = coords[
        ["division", "region", "latitude", "longitude", "match_quality"]
    ].merge(grid, how="outer", on=["division", "region"], validate="one_to_one")
    if (
        len(sites) != 65
        or sites.isna().any().any()
        or len(grid[["grid_lat", "grid_lon"]].drop_duplicates()) != 59
        or ((grid[["grid_lat", "grid_lon"]] * 4) % 1 != 0).any().any()
    ):
        raise ValueError("Unexpected district or grid coverage")
    dhaka = df[df.region == "Dhaka"].set_index("date").sort_index()
    city = df[df.region == "Dhaka City"].set_index("date").sort_index()
    if not dhaka.drop(columns="region").equals(city.drop(columns="region")):
        raise ValueError("Expected identical Dhaka and Dhaka City weather")
    sites = sites.loc[sites.region != "Dhaka City"].sort_values(["division", "region"])
    sites["headquarters"] = sites.region == sites.division
    all_sites = monthly(df)
    single = monthly(df, headquarters=True)
    if (
        len(df) != 65 * 1400
        or len(all_sites) != 368
        or all_sites.division.nunique() != 8
        or not all_sites[["division", "month"]].equals(single[["division", "month"]])
    ):
        raise ValueError("Expected 8 divisions over 46 months in both panels")
    for output, data in [
        ("monthly", all_sites),
        ("headquarters", single),
        ("sites", sites),
    ]:
        data.to_csv(
            HERE / f"{output}.csv",
            index=False,
            float_format="%.12g",
            lineterminator="\n",
        )


if __name__ == "__main__":
    main()
