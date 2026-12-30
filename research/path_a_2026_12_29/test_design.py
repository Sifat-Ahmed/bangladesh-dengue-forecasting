import numpy as np
import pandas as pd
import pytest


def test_reproduces_frozen_one_month() -> None:
    from design import HERE, fixed, load

    d = load()
    ref = pd.read_csv(HERE.parent / "paper_2026_12_28/tables/predictions.csv")
    for m, k in [
        ("history", "history"),
        ("weather", "weather_history"),
        ("index", "suitability_history"),
        ("year", "suitability_history_switch"),
        ("older", "suitability_delayed"),
    ]:
        expected = ref.query(
            "source=='forward' and model==@k and period=='evaluation'"
        ).pivot(index="month", columns="division", values="prediction")
        actual = fixed(d, m, 1).point[24:]
        np.testing.assert_allclose(actual, expected.to_numpy(), rtol=2e-9, atol=1e-7)


@pytest.mark.parametrize("h", [1, 2, 3])
def test_cutoff(h: int) -> None:
    from design import fixed, load, tune

    d = load()
    t = 32
    base = tune(d, "index", h)
    observation = fixed(d, "lag_admit_index", h)
    d.y[t - h :] += 1000
    np.testing.assert_allclose(
        fixed(d, "lag_admit_index", h).point[t], observation.point[t]
    )
    d = load()
    d.y[t - h + 1 :] += 12000
    d.weather[t - h + 1 :] = 300
    alt = tune(d, "index", h)
    np.testing.assert_allclose(alt.point[t], base.point[t])
    assert alt.choice[t] == base.choice[t]
    assert alt.last_train[t] == t - h
    assert observation.last_train[t] == t - h - 1


def test_primary_data() -> None:
    from design import load

    d = load()
    assert d.y.shape == (46, 8) and d.y[24:].sum() == 171076
    assert (d.weather[:, :, 4] >= 0).all()
    assert not np.allclose(d.weather[:, :, 4], d.weather[:, :, 5])
    for site in ("monthly", "headquarters"):
        alt = load(site=site)
        assert np.isfinite(alt.weather).all() and (alt.weather[:, :, 6] > 0).all()


@pytest.mark.parametrize("h", [1, 2, 3])
def test_weather_substitution(h: int) -> None:
    from design import fixed, load, missing_weather

    d = load()
    pred = missing_weather(d, h)
    before = fixed(d, "index", h)
    d.weather[30 - h, :, :3] *= 2
    d.weather[30 - h, :, 5] *= 2
    np.testing.assert_allclose(missing_weather(d, h)[30], pred[30])
    assert not np.allclose(before.point[30], fixed(d, "index", h).point[30])
