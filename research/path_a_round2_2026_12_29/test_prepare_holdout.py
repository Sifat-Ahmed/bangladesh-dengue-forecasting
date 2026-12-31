"""Integration tests for Mendeley V1 daily-to-monthly holdout reconstruction (issue #10)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from holdout.prepare_holdout import (
    DIVISIONS,
    rebuild_from_raw,
    reconstruct_admissions,
    reconstruct_era5,
)
from previous import HERE

from climate_mechanism import temperature_vectorial_kernel as thermal


def _build_mendeley_v1_fixture(raw_dir: Path) -> None:
    """Create a realistic Mendeley V1 schema fixture covering all reconstruction edge cases.

    Exercises:
      - ``includes_dhaka_city`` True vs False rows for Dhaka
      - Rajshahi July-August 2023 printed cumulative subtotals (1056 and 4163)
      - 29-31 July 2024 forward reconstruction from ``new_total_24h``
      - National reconciliation via ``printed_cum_admitted``
      - ERA5 Open-Meteo column names, ``region`` field, and ``Dhaka City`` deduplication
    """
    div_rows: list[dict[str, object]] = []
    nat_rows: list[dict[str, object]] = []

    # Month-end cumulative targets across key edge-case dates in 2023 and 2024.
    schedule = [
        ("2023-06-30", {d: 500 for d in DIVISIONS}),
        # Rajshahi raw district sum exceeds printed 1056 by +9 -> script must apply 1056.
        ("2023-07-31", {**{d: 1000 for d in DIVISIONS}, "Rajshahi": 1065}),
        # Rajshahi raw district sum exceeds printed 4163 by +9 -> script must apply 4163.
        ("2023-08-31", {**{d: 2000 for d in DIVISIONS}, "Rajshahi": 4172}),
        ("2024-06-30", {d: 300 for d in DIVISIONS}),
        ("2024-07-28", {d: 400 for d in DIVISIONS}),
        # Corrupted 2024-07-31 cumulative values that must be replaced by Jul 28 + Jul 29-31 daily.
        ("2024-07-29", {d: 410 for d in DIVISIONS}),
        ("2024-07-30", {d: 420 for d in DIVISIONS}),
        ("2024-07-31", {d: 9999 for d in DIVISIONS}),
    ]
    for date_str, cum_map in schedule:
        daily_inc = 10 if date_str in {"2024-07-29", "2024-07-30", "2024-07-31"} else 5
        nat_printed = 0
        for div in DIVISIONS:
            val = cum_map[div]
            div_rows.append(
                {
                    "date": date_str,
                    "division": div,
                    "includes_dhaka_city": div == "Dhaka",
                    "new_total_24h": daily_inc,
                    "cum_admitted": val,
                }
            )
            if div == "Dhaka":
                # Extra Dhaka city-exclusive row that must be ignored.
                div_rows.append(
                    {
                        "date": date_str,
                        "division": "Dhaka",
                        "includes_dhaka_city": False,
                        "new_total_24h": 1,
                        "cum_admitted": max(0, val - 200),
                    }
                )
            if date_str == "2023-07-31" and div == "Rajshahi":
                nat_printed += 1056
            elif date_str == "2023-08-31" and div == "Rajshahi":
                nat_printed += 4163
            elif date_str == "2024-07-31":
                nat_printed += 400 + 30  # Jul 28 (400) + 3 days * 10
            else:
                nat_printed += val
        nat_rows.append(
            {
                "date": date_str,
                "printed_cum_admitted": nat_printed,
            }
        )

    pd.DataFrame(div_rows).to_csv(
        raw_dir / "dengue_division_daily.csv", index=False, lineterminator="\n"
    )
    pd.DataFrame(nat_rows).to_csv(
        raw_dir / "dengue_national_daily.csv", index=False, lineterminator="\n"
    )

    # Weather fixture with 2 days in Jan 2023 across all 8 HQ regions + 1 extra Dhaka district + Dhaka City.
    wx_rows: list[dict[str, object]] = []
    coord_rows: list[dict[str, object]] = []
    regions: list[tuple[str, str, float]] = [(d, d, 25.0) for d in DIVISIONS]
    regions.append(("Gazipur", "Dhaka", 27.0))
    regions.append(("Dhaka City", "Dhaka", 40.0))  # Must be deduplicated out!
    for reg, div, temp in regions:
        coord_rows.append(
            {"region": reg, "division": div, "latitude": 23.7, "longitude": 90.4}
        )
        for day in ("2023-01-01", "2023-01-02"):
            wx_rows.append(
                {
                    "date": day,
                    "region": reg,
                    "division": div,
                    "grid_lat": 23.75,
                    "grid_lon": 90.5,
                    "temperature_2m_max": temp + 4.0,
                    "temperature_2m_min": temp - 4.0,
                    "temperature_2m_mean": temp,
                    "relative_humidity_2m_mean": 75.0,
                    "precipitation_sum": 10.0,
                    "wind_speed_10m_max": 10.8,  # 3.0 m/s
                }
            )
    pd.DataFrame(wx_rows).to_csv(
        raw_dir / "weather_district_daily.csv", index=False, lineterminator="\n"
    )
    pd.DataFrame(coord_rows).to_csv(
        raw_dir / "district_coordinates.csv", index=False, lineterminator="\n"
    )


def test_prepare_holdout_mendeley_v1_schema_end_to_end(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"
    raw_dir.mkdir()
    _build_mendeley_v1_fixture(raw_dir)

    adm, recon, era5_all, era5_hq = rebuild_from_raw(
        raw_dir, out_dir, end_month="2024-07", verify_hashes=False
    )

    # All three CSVs written cleanly with exact column order.
    assert (out_dir / "admissions_2022_2026.csv").is_file()
    assert (out_dir / "era5_monthly_2022_2026.csv").is_file()
    assert (out_dir / "era5_headquarters_2022_2026.csv").is_file()
    assert list(adm.columns) == ["month", "division", "admissions"]
    expected_wx_cols = [
        "division",
        "month",
        "temperature_c",
        "rain_mm",
        "humidity_percent",
        "wind_ms",
        "daily_mean_kernel",
        "dtr_c",
    ]
    assert list(era5_all.columns) == expected_wx_cols
    assert list(era5_hq.columns) == expected_wx_cols

    # National reconciliation exact zero across all months.
    assert recon["diff"].eq(0).all()

    # Rajshahi July-August 2023 printed subtotals applied (1056 - 500 = 556; 4163 - 1056 = 3107).
    idx = adm.set_index(["month", "division"])["admissions"]
    assert int(idx.loc[("2023-07", "Rajshahi")]) == 556
    assert int(idx.loc[("2023-08", "Rajshahi")]) == 3107

    # July 2024 forward reconstruction: Jul 28 (400) + 3*10 = 430; increment over Jun (300) = 130.
    for div in DIVISIONS:
        assert int(idx.loc[("2024-07", div)]) == 130

    # ERA5 Dhaka City deduplicated: Dhaka mean temp is mean(25, 27) = 26.0 (not distorted by 40.0).
    dhaka_all = era5_all[era5_all["division"] == "Dhaka"].iloc[0]
    dhaka_hq = era5_hq[era5_hq["division"] == "Dhaka"].iloc[0]
    assert np.isclose(float(dhaka_all["temperature_c"]), 26.0)
    assert np.isclose(float(dhaka_all["daily_mean_kernel"]), thermal(26.0))
    assert np.isclose(float(dhaka_all["rain_mm"]), 20.0)
    assert np.isclose(float(dhaka_all["wind_ms"]), 3.0)
    assert np.isclose(float(dhaka_all["dtr_c"]), 8.0)
    assert np.isclose(float(dhaka_hq["temperature_c"]), 25.0)
    assert np.isclose(float(dhaka_hq["daily_mean_kernel"]), thermal(25.0))


def test_prepare_holdout_rejects_missing_columns() -> None:
    with pytest.raises(ValueError, match="missing required columns"):
        reconstruct_admissions(pd.DataFrame({"date": []}), pd.DataFrame({"date": []}))
    with pytest.raises(ValueError, match="missing required columns"):
        reconstruct_era5(pd.DataFrame({"date": []}), pd.DataFrame({"region": []}))


def test_prepare_holdout_matches_committed_hashes_if_raw_present(
    tmp_path: Path,
) -> None:
    """When local raw Mendeley V1 CSVs are available, verify exact SHA-256 parity."""
    raw_candidates = [
        HERE.parents[2]
        / "_private_archive"
        / "research"
        / "eval_2026_independent"
        / "raw",
    ]
    raw_dir = next(
        (p for p in raw_candidates if (p / "dengue_division_daily.csv").is_file()),
        None,
    )
    if raw_dir is None:
        pytest.skip("Raw Mendeley V1 CSVs not present locally")

    out_dir = tmp_path / "rebuilt"
    admissions, recon, _, _ = rebuild_from_raw(raw_dir, out_dir, verify_hashes=True)
    assert len(admissions) == 59 * 8
    assert len(recon) == 59
    assert recon["diff"].eq(0).all()

    hashes = json.loads((HERE / "holdout" / "hashes.json").read_text(encoding="utf8"))
    for name in (
        "admissions_2022_2026.csv",
        "era5_monthly_2022_2026.csv",
        "era5_headquarters_2022_2026.csv",
    ):
        actual = hashlib.sha256((out_dir / name).read_bytes()).hexdigest()
        assert actual == hashes["holdout_inputs"][name], f"Hash mismatch for {name}"
