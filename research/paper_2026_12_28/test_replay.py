"""Regression tests for the dated replay."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from replay import SPECS, intervals, point
from scores import paired_differences, summary
from sources import REVIEW, build_counts, read_daily, series_for


def test_both_boundaries() -> None:
    d = read_daily()
    a, b = build_counts(d), build_counts(d, reverse=True)
    assert a.shape == b.shape == (46, 8)
    assert a.loc["2024-07-01"].sum() == 2669
    assert a.loc["2024-08-01"].sum() == 6521
    assert (a - b).at[pd.Timestamp("2024-07-01"), "Chattogram"] == 3
    assert (a - b).at[pd.Timestamp("2024-07-01"), "Mymensingh"] == -3
    assert (a != b).to_numpy().sum() == 4
    assert a.loc["2023-07-01"].sum() == 43854
    assert a.loc["2023-09-01"].sum() == 79598
    assert a.to_numpy().min() >= 0
    assert (
        a.sum(axis=1).tolist()
        == pd.read_csv(REVIEW / "national_check.csv").local_national[:46].tolist()
    )
    assert len(series_for(a)) == 8


def test_no_lookahead_to_august() -> None:
    d = read_daily()
    baseline = build_counts(d)
    d.loc[d["date"] == pd.Timestamp("2024-08-01"), "new_total_24h"] = 9999
    pd.testing.assert_frame_equal(build_counts(d), baseline)
    d.loc[d["date"] == pd.Timestamp("2024-07-30"), "new_total_24h"] = np.nan
    with pytest.raises(ValueError):
        build_counts(d)


def test_predictors_are_prior_only() -> None:
    panel = series_for(build_counts(read_daily()))
    i = 30
    p = point(panel, i)
    np.testing.assert_array_equal(p["last_month"], [s.cases[i - 1] for s in panel])
    np.testing.assert_array_equal(p["last_year"], [s.cases[i - 12] for s in panel])
    changed = [
        replace(
            s, cases=s.cases.copy(), climate=s.climate.copy(), shares=s.shares.copy()
        )
        for s in panel
    ]
    for c in changed:
        c.cases[i:] = 1e7
        c.climate[i:] = 0
        c.shares[:] = 0
    pd.testing.assert_frame_equal(p, point(changed, i))
    for c in changed:
        c.climate[i - 1] = 0
    np.testing.assert_allclose(
        point(changed, i)["weather_delayed"], p["weather_delayed"]
    )
    assert set(SPECS).issubset(p.columns)
    assert not np.allclose(point(changed, i)["weather_history"], p["weather_history"])


def test_width_excludes_current_residuals() -> None:
    actual = np.arange(1, 33, dtype=float).reshape(4, 8)
    expected = np.full_like(actual, 3.0)
    lo, hi = intervals(actual, expected)
    assert np.isnan(hi[0]).all()
    assert (lo[1:] >= 0).all()
    # ceil(0.8 * (8+1)) = 8, max log-error in first month is log(9/4).
    np.testing.assert_allclose(hi[1], 8.0)
    actual[1:] = 1e6
    np.testing.assert_allclose(hi[1], intervals(actual, expected)[1][1])


def test_scores() -> None:
    z = pd.DataFrame(
        [
            ("main", "a", m, d, 0, 1, 0, 1)
            for m in ["2024-01", "2024-02"]
            for d in ["A", "B"]
        ],
        columns=[
            "source",
            "model",
            "month",
            "division",
            "actual",
            "prediction",
            "low",
            "high",
        ],
    )
    rows = pd.concat([z, z.assign(model="b", prediction=0)])
    s = summary(rows).set_index("model")
    assert s.at["a", "macro_log_rmse"] == pytest.approx(np.log(2))
    assert s.at["a", "mae"] == 1
    assert s.at["b", "coverage"] == 1
    diff = paired_differences(rows, "a", "b", 2)
    assert diff["delta"] == pytest.approx(np.log(2))
    assert diff["wins"] == 0
    with pytest.raises(ValueError):
        paired_differences(rows.iloc[:-1], "a", "b", 2)


def test_published_outputs(tmp_path: Path) -> None:
    from build import build

    build(tmp_path)
    p = pd.read_csv(tmp_path / "predictions.csv")
    assert p.month.min() == "2023-01" and p.month.max() == "2025-10"
    assert not p.duplicated(["source", "model", "month", "division"]).any()
    assert p.groupby(["source", "model"]).size().eq(34 * 8).all()
    s = pd.read_csv(tmp_path / "scores.csv")
    assert s.n.eq(176).all() and len(s) == 33
    assert len(pd.read_csv(tmp_path / "paired.csv")) == 81
    assert set(p.source) == {"forward", "reverse", "original"}
    assert p[p.period == "evaluation"].groupby("source").month.nunique().eq(22).all()
    assert len(pd.read_csv(tmp_path / "scenarios.csv")) == 3 * 3 * 3
    for _, g in p[p.period == "evaluation"].groupby(["model", "source"]):
        assert (g.low <= g.prediction).all() and (g.prediction <= g.high).all()
