"""Behavioral checks for corrected kernels and leakage-free recursion."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from climate_mechanism import (
    lagged_climate_features,
    rain_habitat_candidate,
    temperature_vectorial_kernel,
)
from dengue.data import load_national, load_panel
from dengue.fitting import Spec, fit, predict
from thermal import adult_lifespan, egg_to_adult_survival

ROOT = Path(__file__).resolve().parents[1]


def test_thermal_limits_optimum_and_demography():
    temp = np.linspace(0, 45, 901)
    value = np.array([temperature_vectorial_kernel(t) for t in temp])
    assert np.isfinite(value).all()
    assert (value >= 0).all()
    assert 26 <= temp[value.argmax()] <= 30
    assert temperature_vectorial_kernel(10) == 0
    assert temperature_vectorial_kernel(38) == 0
    assert 0 < egg_to_adult_survival(28) <= 1
    assert adult_lifespan(28) > 0


def test_rain_monthly_baseline_and_monsoon():
    assert rain_habitat_candidate(0) == 30
    assert rain_habitat_candidate(300) > rain_habitat_candidate(100)
    assert rain_habitat_candidate(600) > rain_habitat_candidate(0)
    assert rain_habitat_candidate(1500) >= 30
    # Conversion of daily mean 10 mm over a 30-day month gives the monthly peak.
    assert rain_habitat_candidate(10 * 30) == pytest.approx(30 + 300 / np.e)


@pytest.mark.parametrize(
    "rain,scale,h0", [(-1, 300, 30), (0, 0, 30), (1, 300, -1), (np.nan, 300, 30)]
)
def test_rain_rejects_invalid(rain, scale, h0):
    with pytest.raises(ValueError):
        rain_habitat_candidate(rain, scale, h0)


def test_lags_do_not_use_current_weather():
    t, r = np.full(12, 28.0), np.full(12, 300.0)
    baseline = lagged_climate_features(t, r)
    t[8], r[8] = 10, 0
    changed = lagged_climate_features(t, r)
    np.testing.assert_array_equal(baseline[:9], changed[:9])
    assert np.isnan(baseline[:3]).all()


def test_all_divisions_have_verified_daily_to_monthly_rain():
    panel, qa = load_panel(ROOT)
    assert len(panel) == len(qa) == 8
    assert all(len(s.cases) == 46 for s in panel)
    assert qa.max_monthly_rain.min() > 300


@pytest.mark.parametrize(
    "family", ["state_only", "memory", "climate_kernel_state_switch"]
)
def test_test_outcomes_cannot_change_fit_or_predictions(family):
    panel, _ = load_panel(ROOT)
    altered = []
    for s in panel:
        cases = s.cases.copy()
        cases[s.dates.year >= 2024] = 9999999
        altered.append(replace(s, cases=cases))
    spec = Spec(family)
    a, b = fit(panel, "2023-12-01", spec), fit(altered, "2023-12-01", spec)
    np.testing.assert_array_equal(a.coef, b.coef)
    p = predict(a, panel, "2024-01-01", "2025-10-01")
    q = predict(b, altered, "2024-01-01", "2025-10-01")
    np.testing.assert_array_equal(p.predicted, q.predicted)


def test_switch_not_estimable_from_2022():
    panel, _ = load_panel(ROOT)
    base = fit(panel, "2022-12-01", Spec("state_only"))
    switch = fit(panel, "2022-12-01", Spec("state_only_switch"))
    assert not switch.switch_identifiable
    p = predict(base, panel, "2023-01-01", "2023-12-01")
    q = predict(switch, panel, "2023-01-01", "2023-12-01")
    np.testing.assert_allclose(p.predicted, q.predicted, rtol=1e-10)


def test_spatial_fit_excludes_target_and_scenario_is_explicit():
    panel, _ = load_panel(ROOT)
    training = [s for s in panel if s.division != "Dhaka"]
    model = fit(training, "2023-12-01", Spec("climate_kernel_state_switch"))
    assert "Dhaka" not in model.divisions
    assert model.switch_identifiable
    national = [load_national(ROOT)]
    a = fit(national, "2024-12-01", Spec("state_switch", switch_2025=0))
    b = fit(national, "2024-12-01", Spec("state_switch", switch_2025=1))
    np.testing.assert_array_equal(a.coef, b.coef)
    assert not np.allclose(
        predict(a, national, "2025-01-01", "2025-12-01").predicted,
        predict(b, national, "2025-01-01", "2025-12-01").predicted,
    )
