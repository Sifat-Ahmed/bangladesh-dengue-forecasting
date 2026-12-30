"""Independent count, chronology and error checks for the repository comparison."""

import numpy as np
import pandas as pd
import pytest
from previous import HERE, T


def test_comparison() -> None:
    from overlap import aligned, scores

    data = aligned()
    assert len(data) == 176 * 3 * 3 * 8
    one = data.query("model=='Ridge' and stage=='S10' and climate=='none' and h==1")
    assert one.y.sum() == 171119 and one.actual.sum() == 171076
    assert one.actual.ne(one.y).sum() == 47
    assert abs(one.actual - one.y).sum() == 2929
    assert (one.month.min(), one.month.max()) == ("2024-01", "2025-10")
    target = pd.read_csv(T / "points.csv").query("model=='history' and h==1")
    match = one.merge(target, on=["division", "month"], validate="1:1")
    assert (match.actual_x == match.actual_y).all()
    result = scores(data)
    assert len(result) == 3 * 3 * 8 * 2
    for scale, goal in [("archive", 0.8575), ("study", 0.8157)]:
        row = result.query(
            "model=='Ridge' and stage=='S10' and climate=='none' and h==1 and outcome==@scale"
        ).iloc[0]
        assert row.macro == pytest.approx(goal, abs=0.00006)
        assert row.delta == 0
    for source, expected in [
        ("archive", (0.0279756, -122.443055)),
        ("study", (0.0277144, -122.650088)),
    ]:
        weather = result.query(
            "model=='Ridge' and stage=='S10' and climate=='ERA5' and h==1 and outcome==@source"
        ).iloc[0]
        assert (weather.delta, weather.delta_mae) == pytest.approx(expected, abs=1e-6)
    assert np.isfinite(result.macro).all()
    assert (HERE / "evidence" / "matched_scores.csv").is_file()


def test_missing_duplicate_or_shifted() -> None:
    from overlap import aligned, scores

    d = aligned()
    for bad in [
        d.iloc[1:],
        pd.concat([d, d.iloc[[0]]]),
        d.assign(h=2),
        d.assign(t=d.t + 1),
        d.assign(T=d["T"] + 1),
    ]:
        with pytest.raises(ValueError):
            scores(bad)
