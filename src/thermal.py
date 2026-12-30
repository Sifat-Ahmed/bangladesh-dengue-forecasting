"""Thermal trait functions for the Dhaka dengue model.

Published trait curves only; no wet-lab/genetic-engineering procedures.
"""

from __future__ import annotations

import math


def briere(T: float, c: float, tmin: float, tmax: float) -> float:
    if T <= tmin or T >= tmax:
        return 0.0
    return c * T * (T - tmin) * math.sqrt(tmax - T)


def quadratic(T: float, c: float, tmin: float, tmax: float) -> float:
    if T <= tmin or T >= tmax:
        return 0.0
    return c * (T - tmin) * (T - tmax)


def biting_rate(T: float) -> float:
    return briere(T, 2.02e-4, 13.35, 40.08)


def egg_laying_rate(T: float) -> float:
    return briere(T, 8.56e-3, 14.58, 34.61)


def egg_to_adult_development_rate(T: float) -> float:
    return briere(T, 7.86e-5, 11.36, 39.17)


def dengue_extrinsic_incubation_rate(T: float) -> float:
    return briere(T, 6.65e-5, 10.68, 45.90)


def mosquito_to_human_probability(T: float) -> float:
    # Published Ae. aegypti dengue curve.
    return briere(T, 8.49e-4, 17.05, 35.83)


def human_to_mosquito_probability(T: float) -> float:
    # Published Ae. aegypti dengue curve.
    return briere(T, 4.91e-4, 12.22, 37.46)


def egg_to_adult_survival(T: float) -> float:
    """Probability; Mordecai-derived curves, doi:10.1038/s41467-021-21496-7 Table 3."""
    return min(1.0, quadratic(T, -5.99e-3, 13.56, 38.29))


def adult_lifespan(T: float) -> float:
    """Lifespan in days; same published trait table."""
    return quadratic(T, -0.148, 9.16, 37.73)
