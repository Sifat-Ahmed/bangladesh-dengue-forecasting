import numpy as np
import pandas as pd
import pytest
from design import fixed, load


def test_interval_scores() -> None:
    from calibration import wis

    a = np.array([1.0, 2.0])
    q = np.repeat(a[:, None], 7, axis=1)
    assert np.allclose(wis(a, q), 0)
    assert np.allclose(wis(a + 1, q), 1)
    assert np.allclose(wis(a + 1, q, True), np.log(a + 2) - np.log(a + 1))
    with pytest.raises(ValueError):
        wis(a, q[:, ::-1] + np.arange(7)[::-1])


def test_signed_quantiles() -> None:
    from calibration import residual_dist

    d = load()
    pred = fixed(d, "index", 3).point
    q, pit, n = residual_dist(d.y, pred, 24, 3)
    assert n == 4 and np.all(np.diff(q, axis=1) >= 0)
    assert np.all((pit >= 0) & (pit <= 1))
    d.y[:18] += 2000
    d.y[22:] += 5000
    d.y[18:22, 1:] += 500
    alt, _, _ = residual_dist(d.y, pred, 24, 3)
    np.testing.assert_allclose(q[0], alt[0])
    assert not np.allclose(q[1:], alt[1:])


def test_nb_cutoffs() -> None:
    from calibration import nb

    d = load()
    a = nb(d, 3, "index")
    d.y[22:] += 10000
    b = nb(d, 3, "index")
    np.testing.assert_allclose(a.iloc[:8].point, b.iloc[:8].point)
    assert a.shape[0] == 176 and a["size"].min() > 0
    assert np.all(a.q10 <= a.q50) and np.all(a.q50 <= a.q90)


def test_nonwrapping() -> None:
    from evaluation import blocks, paired

    i = blocks(3)
    assert i.shape == (4000, 22)
    assert i[:, :12].max() < 12 and i[:, 12:].min() >= 12
    assert np.all(np.diff(i[:, :3]) == 1)
    assert np.all(np.diff(i[:, 12:15]) == 1)
    y = np.arange(176, dtype=float).reshape(22, 8)
    assert paired(y, y, y, 3)["upper"] == 0


def test_results() -> None:
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from build_revision import run

    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        run(path)
        scores = pd.read_csv(path / "summary.csv")
        assert scores.n.eq(176).all()
        assert scores.groupby("model").size().eq(3).all()
        ix = scores.query("h==1").set_index("model")
        assert ix.loc["history", "macro"] == pytest.approx(0.671586505)
        assert ix.loc["index", "macro"] == pytest.approx(0.638070784)
        q = pd.read_csv(path / "probabilities.csv")
        assert q.wis_log.ge(0).all() and q.wis.ge(0).all() and q.pit.between(0, 1).all()
        assert q.groupby(["model", "h"]).size().eq(176).all()
        assert q.q05.le(q.q10).all() and q.q90.le(q.q95).all()
        assert q.query("model=='local_index'").groupby("h").ncal.min().to_list() == [
            6,
            5,
            4,
        ]


def test_recent_only() -> None:
    from calibration import residual_dist

    d = load()
    p = fixed(d, "index", 3).point
    _, _, n = residual_dist(d.y, p, 30, 3, start=24)
    assert n == 4
    with pytest.raises(ValueError):
        residual_dist(d.y, p, 25, 3, start=24)


def test_calibration_and_census() -> None:
    from calibration import offset_population, residual_dist

    d = load()
    pred = fixed(d, "index", 1).point
    q, _, n = residual_dist(d.y, pred, 30, 1, scaled=True)
    assert n == 96 and np.all(q >= 0)
    d.y[30:] += 12345
    np.testing.assert_allclose(q, residual_dist(d.y, pred, 30, 1, scaled=True)[0])
    assert offset_population("2023-10").sum() == 165158616
    assert offset_population("2023-11").sum() == 165158616
    assert (offset_population("2023-10") != offset_population("2023-11")).any()


def test_quantile_contrasts() -> None:
    from evaluation import score_contrast

    a = np.arange(176, dtype=float).reshape((22, 8))
    b = score_contrast(a + 2, a, 3)
    assert b["delta"] == b["lower"] == b["upper"] == 2
    assert b["wins"] == 0
