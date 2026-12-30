"""Checks for the dated comparison only. Never read later outcomes."""

from pathlib import Path

import comparison
import pandas as pd
import pytest


def test_new_year_and_missing_boundary() -> None:
    days = pd.date_range("2022-12-31", "2023-04-30", freq="ME")
    ytd = pd.Series([18.0, 3.0, None, 10.0, 14.0], index=days)
    result = comparison.increments(ytd)
    assert result.iloc[1] == 3
    assert result.iloc[2:4].isna().all()
    assert result.iloc[4] == 4
    with pytest.raises(ValueError):
        comparison.increments(ytd.drop(days[2]))


def test_city_is_included_once() -> None:
    d = pd.DataFrame(
        {
            "division": ["Dhaka", "Dhaka", "Barishal"],
            "includes_dhaka_city": [False, True, False],
            "n": [3, 7, 1],
        }
    )
    assert comparison.city_inclusive(d).n.tolist() == [7, 1]


def test_replay(tmp_path: Path) -> None:
    comparison.run(tmp_path)
    months = pd.read_csv(tmp_path / "national_check.csv")
    assert len(months) == 56 and months.month.max() == "2026-08"
    disputes = months.dropna(subset=["local_panel"])
    assert len(disputes) == 46
    assert (disputes.local_national != disputes.local_panel).sum() == 29
    assert (disputes.local_national == disputes.from_printed_ytd).all()
    assert months.loc[
        months.from_printed_ytd != months.local_national, "month"
    ].tolist() == ["2025-11", "2025-12"]
    assert len(pd.read_csv(tmp_path / "daily_differences.csv")) == 210
    d = pd.read_csv(tmp_path / "division_check.csv")
    assert len(d) == 368 and d.from_division_ytd.isna().sum() == 16
    folds = pd.read_csv(tmp_path / "paired_folds.csv")
    assert len(folds) == 144 and folds.isna().sum().sum() == 0
    ref = pd.read_csv(comparison.ROOT / "results/panel_switch_paired_v0_6_1.csv")
    ref = ref.loc[ref.design == "conditional_spatial_2023"]
    merged = folds[folds.source == "original"].merge(
        ref, on=["family", "fold"], validate="1:1"
    )
    assert len(merged) == 48
    assert (merged.delta - merged.delta_log_rmse).abs().max() < 1e-10
    assert (folds["switch"] - folds["base"] - folds.delta).abs().max() < 1e-10
    new = folds[folds.source == "month_end"]
    assert (new[new.family == "climate_state"].delta < 0).sum() == 4
    assert (new[new.family == "climate_kernel_state"].delta < 0).sum() == 4

    printed = folds[folds.source == "printed_subtotals"]
    assert len(printed) == 48
    assert (printed[printed.family == "climate_state"].delta < 0).sum() == 4
    assert (printed[printed.family == "climate_kernel_state"].delta < 0).sum() == 4
