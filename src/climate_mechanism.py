"""Candidate monthly habitat and temperature-dependent relative R0 kernels.

Rain input MUST be accumulated mm/month. Defaults are development assumptions.
Thermal form: Mordecai 2017, doi:10.1371/journal.pntd.0005568.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from thermal import (
    adult_lifespan,
    biting_rate,
    dengue_extrinsic_incubation_rate,
    egg_laying_rate,
    egg_to_adult_development_rate,
    egg_to_adult_survival,
    human_to_mosquito_probability,
    mosquito_to_human_probability,
)


def rain_habitat_candidate(
    rain_mm: float,
    scale_mm: float = 300.0,
    h0: float = 30.0,
) -> float:
    """h0 + R exp(-R/s); R, s, habitat-equivalent h0 in monthly mm.

    A fitted regression coefficient absorbs amplitude. Nonzero h0 represents
    persistent urban habitat. h0 and s require sensitivity analysis.
    """
    if not all(math.isfinite(x) for x in (rain_mm, scale_mm, h0)):
        raise ValueError("rain and habitat parameters must be finite")
    if rain_mm < 0 or scale_mm <= 0 or h0 < 0:
        raise ValueError("rain/h0 must be nonnegative and scale positive")
    return h0 + rain_mm * math.exp(-rain_mm / scale_mm)


def temperature_vectorial_kernel(temp_c: float) -> float:
    """sqrt(a²bc exp(-mu/PDR) EFD pEA MDR / mu³), with daily rates.

    Unnormalized suitability covariate, not a population R0 estimate.
    """
    if not math.isfinite(temp_c):
        raise ValueError("temperature must be finite")
    lifespan = adult_lifespan(temp_c)
    pdr = dengue_extrinsic_incubation_rate(temp_c)
    if lifespan <= 0 or pdr <= 0:
        return 0.0
    mu = 1.0 / lifespan
    value = (
        biting_rate(temp_c) ** 2
        * mosquito_to_human_probability(temp_c)
        * human_to_mosquito_probability(temp_c)
        * math.exp(-mu / pdr)
        * egg_laying_rate(temp_c)
        * egg_to_adult_survival(temp_c)
        * egg_to_adult_development_rate(temp_c)
        / mu**3
    )
    return math.sqrt(max(value, 0.0))


def climate_suitability(
    temp_c: float,
    rain_mm: float,
    rain_scale_mm: float = 300.0,
    h0: float = 30.0,
) -> float:
    return temperature_vectorial_kernel(temp_c) * rain_habitat_candidate(
        rain_mm, rain_scale_mm, h0
    )


def lagged_climate_features(
    temperature: ArrayLike,
    rainfall: ArrayLike,
    temp_lag: int = 1,
    rain_lag: int = 3,
    rain_scale_mm: float = 300.0,
    h0: float = 30.0,
) -> NDArray[np.float64]:
    """Lag monthly temperature means and accumulated monthly precipitation."""
    t, r = np.asarray(temperature, dtype=float), np.asarray(rainfall, dtype=float)
    if t.ndim != 1 or t.shape != r.shape or min(temp_lag, rain_lag) < 0:
        raise ValueError("equal 1D inputs and nonnegative lags required")
    out = np.full(len(t), np.nan)
    for i in range(max(temp_lag, rain_lag), len(t)):
        out[i] = climate_suitability(
            t[i - temp_lag], r[i - rain_lag], rain_scale_mm, h0
        )
    return out
