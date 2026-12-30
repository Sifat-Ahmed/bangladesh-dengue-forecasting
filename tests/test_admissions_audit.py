from pathlib import Path

import pandas as pd
import pytest

from dengue.admissions_audit import aggregate_daily

ROOT = Path(__file__).resolve().parents[1]


def test_daily_aggregation_matches_all_panel_months():
    raw = pd.read_csv(ROOT / "research/admissions_audit/upstream_daily.csv")
    result = aggregate_daily(raw)
    panel = pd.read_csv(ROOT / "data/raw/panel.csv")
    panel["month"] = pd.to_datetime(panel.year_month)
    merged = result.merge(panel, on=["division", "month"], validate="one_to_one")
    assert len(merged) == 368
    assert merged.daily_sum.eq(merged.Patients).all()


@pytest.mark.parametrize("problem", ["missing", "duplicate", "negative", "fractional"])
def test_refuses_invalid_daily_panel(problem):
    frame = pd.read_csv(ROOT / "research/admissions_audit/upstream_daily.csv")
    if problem == "missing":
        frame = frame.iloc[1:]
    elif problem == "duplicate":
        frame = pd.concat([frame, frame.iloc[:1]])
    else:
        frame["Patients"] = frame.Patients.astype(float)
        frame.loc[0, "Patients"] = -1 if problem == "negative" else 0.5
    with pytest.raises(ValueError):
        aggregate_daily(frame)
