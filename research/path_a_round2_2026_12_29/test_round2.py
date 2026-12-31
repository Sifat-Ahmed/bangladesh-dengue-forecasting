import numpy as np
import pandas as pd
import pytest


@pytest.mark.parametrize("h", [1, 2, 3])
def test_rate_and_origin(h: int) -> None:
    from comparison2 import inputs, select
    from previous import MONTHS, load, offset_population

    d = load()
    t = 24
    train, y, x, pop = inputs(d, "index", h, t, "rate")
    assert len(y) == t - h + 1 - (5 + h)
    np.testing.assert_allclose(pop, offset_population(MONTHS[t - h]))
    z = np.log1p(d.y / (pop / 1e6))
    np.testing.assert_allclose(x[:, 4], z[t - h])
    np.testing.assert_allclose(x[:, 5], z[t - h - 5 : t - h + 1].mean(axis=0))
    np.testing.assert_allclose(train[-1, :, 4], z[t - 2 * h])
    scores = np.arange(46 * 3, dtype=float).reshape(46, 3)
    scores[t - h + 1 :, 2] = -10000
    assert select(scores, t, h)[0] == 1
    d.y[t - h + 1 :] += 30000
    d.weather[t - h + 1 :] += 45
    for a, b in zip((train, y, x, pop), inputs(d, "index", h, t, "rate"), strict=True):
        np.testing.assert_allclose(a, b)


def test_centering() -> None:
    from comparison2 import centered
    from previous import fixed, load, residual_dist

    d = load()
    for h in (1, 2, 3):
        p = fixed(d, "index", h).point
        for t in range(24, 46):
            q, u, n = centered(d.y, p, t, h)
            np.testing.assert_allclose(q[:, 3], p[t], atol=1e-9)
            assert (np.diff(q) >= 0).all() and (q >= 0).all()
            original, _, n0 = residual_dist(d.y, p, t, h, scaled=True)
            assert n == n0 and (u >= 0).all() and (u <= 1).all()
            # The original median can be truncated at zero after inverse transformation.
            valid = original[:, 3] > 0
            np.testing.assert_allclose(
                np.log1p(q[valid, -1]) - np.log1p(q[valid, 3]),
                np.log1p(original[valid, -1]) - np.log1p(original[valid, 3]),
                atol=1e-8,
            )
            assert (q[~valid, 0] == 0).all()
            y = d.y.copy()
            y[t - h + 1 :] += 50000
            np.testing.assert_allclose(centered(y, p, t, h)[0], q)


def test_reference_comparisons() -> None:
    from comparison2 import ridge_checks
    from previous import load

    d = load()
    frame = ridge_checks(d)
    assert len(frame) == 176 * 4 * 3
    assert set(frame.model) == {
        "centered_index",
        "centered_history",
        "scaled_index",
        "scaled_history",
    }
    one = frame.query("model=='centered_index' and h==1")
    assert (one.q50 - one.actual).abs().mean() == pytest.approx(289.69257, abs=0.001)
    assert pd.notna(frame).all().all()


def test_nb_origin() -> None:
    from extension import count_panel
    from previous import T, load

    d = load()
    rows, choices = count_panel(d, 3, "index", until=25)
    assert set(choices["scale"]) == {"rate", "raw"}
    assert (choices["n_inner"] == 6).all()
    old = pd.read_csv(T / "probabilities.csv").query(
        "h==3 and model=='nb_index' and month=='2024-01'"
    )
    np.testing.assert_allclose(
        rows.query("model=='raw1_index'").point, old.point, rtol=1e-5
    )
    d.y[22:] += 60000
    d.weather[22:] += 40
    after, alt = count_panel(d, 3, "index", until=25)
    pd.testing.assert_frame_equal(choices, alt)
    np.testing.assert_allclose(
        rows[["point", "q05", "q50", "q95"]], after[["point", "q05", "q50", "q95"]]
    )
    assert rows.model.nunique() == len(rows) // 8
    assert (rows.q05 <= rows.q95).all() and rows.pit.between(0, 1).all()


def test_inner_grid() -> None:
    from comparison2 import select

    loss = np.full((46, 3, 8), 10.0)
    loss[:, 0, :] = 11
    loss[12:24, 2, :] = 0.1
    loss[24:, 0, :] = 0
    a, _, n = select(loss, 24, 1)
    assert n == 12 and a == 100
    loss[23, 2, :] = 1000
    assert select(loss, 24, 1)[0] == 10


def test_rank_tie_tolerance() -> None:
    from comparison2 import TIE_TOL

    y_obs = 1.0
    base = np.concatenate([np.zeros(35), np.array([1.0]), np.full(28, 2.0)])
    perturbed = base.copy()
    perturbed[35] = np.nextafter(1.0, 2.0)

    def _rank(samples: np.ndarray) -> float:
        below = float((samples < y_obs - TIE_TOL).sum())
        ties = float((np.abs(samples - y_obs) <= TIE_TOL).sum())
        return (below + 0.5 * (ties + 1.0)) / (len(samples) + 1.0)

    assert _rank(base) == _rank(perturbed)
