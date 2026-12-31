"""Regression checks for the paired comparisons and both manuscripts."""

import numpy as np
import pandas as pd
from previous import HERE

DATA = HERE / "tables"


def test_same_points_have_no_wins() -> None:
    c = pd.read_csv(DATA / "contrasts.csv")
    same = c[
        c.model.str.startswith("centered_")
        & c.base.str.startswith("scaled_")
        & c.metric.eq("macro")
    ]
    assert len(same) == 18
    assert (same[["delta", "lower", "upper", "wins"]] == 0).all().all()


def test_choice_records() -> None:
    sel = pd.read_csv(DATA / "selection.csv")
    assert len(sel) == 264
    assert not sel.duplicated(["scale", "family", "month", "h"]).any()
    assert (
        sel.last_inner
        == sel.month.map(lambda x: pd.Period(x, freq="M")).sub(sel.h).astype(str)
    ).all()
    np.testing.assert_equal(
        sel.precision.to_numpy(),
        np.array([1, 10, 100])[
            sel[["loss_1", "loss_10", "loss_100"]].to_numpy().argmin(axis=1)
        ],
    )


def test_documents() -> None:
    from paper import article, validate, workshop

    body = article()
    validate(body)
    short = workshop()
    author_line = body.splitlines()[2]
    assert author_line.strip() and "·" in author_line
    assert "hierarchical negative binomial" not in body.lower()
    assert "Author" not in short and len(short.split("## References")[0].split()) < 1000
    for doc in [body, short]:
        assert "{{" not in doc and "−0.046" in doc
        assert all(word in doc for word in ("NB2", "WIS", "1.313", "0.638"))
    assert all(
        term in body for term in ("14,502", "14,130", "−0.088", "Table 6.", "Laplace")
    )
