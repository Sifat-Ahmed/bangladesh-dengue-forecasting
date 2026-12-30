"""Conversion checks use no network access."""

from pathlib import Path

import pandas as pd
import prepare_era5
import pytest

from climate_mechanism import temperature_vectorial_kernel as kernel


def observations() -> pd.DataFrame:
    records = []
    for day in range(1, 30):
        for region in ("Dhaka", "Dhaka City", "Gazipur"):
            gazipur = region == "Gazipur"
            t = (20 if day == 1 else 24) + 4 * gazipur
            records.append(
                {
                    "date": f"2024-02-{day:02d}",
                    "division": "Dhaka",
                    "region": region,
                    "temperature_2m_mean": t,
                    "temperature_2m_min": t - 3,
                    "temperature_2m_max": t + 3 + 4 * gazipur,
                    "precipitation_sum": 1 + 2 * gazipur,
                    "relative_humidity_2m_mean": 80 - 10 * gazipur,
                    "wind_speed_10m_max": 3.6 + 7.2 * gazipur,
                }
            )
    return pd.DataFrame(records)


def test_aggregate_over_districts_then_days() -> None:
    row = prepare_era5.monthly(observations()).iloc[0]
    assert (row.division, row.month) == ("Dhaka", "2024-02")
    assert row.temperature_c == pytest.approx((22 + 28 * 26) / 29)
    assert row.rain_mm == 58
    assert row.humidity_percent == 75
    assert row.wind_ms == pytest.approx(2)
    assert row.dtr_c == 8
    assert row.daily_mean_kernel == pytest.approx((kernel(22) + 28 * kernel(26)) / 29)


def test_headquarters_only() -> None:
    row = prepare_era5.monthly(observations(), headquarters=True).iloc[0]
    assert row.rain_mm == 29
    assert row.dtr_c == 6
    assert row.wind_ms == pytest.approx(1)
    assert row.daily_mean_kernel == pytest.approx((kernel(20) + 28 * kernel(24)) / 29)


def test_missing_or_duplicate_dates_fail() -> None:
    df = observations()
    for invalid in (
        df.iloc[1:],
        pd.concat([df, df.iloc[:1]]),
        df.assign(precipitation_sum=float("nan")),
    ):
        with pytest.raises(ValueError):
            prepare_era5.monthly(invalid)


def test_local_rebuild_rejects_corrupted_file(tmp_path: Path) -> None:
    (tmp_path / "input.csv").write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256"):
        prepare_era5.read_source(tmp_path, "input.csv", "", 7, "0" * 64)
