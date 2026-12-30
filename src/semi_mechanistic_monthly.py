"""Monthly semi-mechanistic climate baseline.

The purpose of this layer is to provide a transparent bridge between raw climate
forcing and the later full host-vector state-space model.

It does NOT use intervention parameters.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize

try:
    from .climate_mechanism import lagged_climate_features
except ImportError:
    from climate_mechanism import lagged_climate_features

EPS = 1e-12


@dataclass
class ClimateBaselineParams:
    intercept: float
    phi: float
    beta_climate: float
    beta_trend: float
    rain_scale_mm: float


def latent_log_intensity(
    temperature,
    rainfall,
    params: ClimateBaselineParams,
    temp_lag=1,
    rain_lag=3,
    initial_log_intensity=0.0,
):
    """Recursive latent transmission intensity.

    log(lambda_t) = intercept + phi*log(lambda_{t-1}+1)
                    + beta_climate*log(climate_kernel_t + eps)
                    + beta_trend*t_scaled

    This is intentionally a first semi-mechanistic layer. The final research
    model replaces this recursion with explicit human/vector states.
    """
    c = lagged_climate_features(
        temperature,
        rainfall,
        temp_lag=temp_lag,
        rain_lag=rain_lag,
        rain_scale_mm=params.rain_scale_mm,
    )
    n = len(c)
    out = np.full(n, np.nan)
    prev = float(initial_log_intensity)
    valid = np.where(np.isfinite(c))[0]
    if not len(valid):
        return out
    t0 = valid[0]
    for t in range(t0, n):
        if not np.isfinite(c[t]):
            continue
        ts = (t - t0) / max(n - t0 - 1, 1)
        eta = (
            params.intercept
            + params.phi * prev
            + params.beta_climate * np.log(c[t] + EPS)
            + params.beta_trend * ts
        )
        out[t] = eta
        prev = eta
    return out


def fit_gaussian_log_cases(
    cases,
    temperature,
    rainfall,
    train_mask,
    temp_lag=1,
    rain_lag=3,
):
    """Fit the semi-mechanistic mean on log(1+cases).

    This optimizer is a deterministic development benchmark, not the final
    Bayesian state-space inference.
    """
    y = np.log1p(np.asarray(cases, dtype=float))
    train_mask = np.asarray(train_mask, dtype=bool)

    def unpack(x):
        return ClimateBaselineParams(
            intercept=x[0],
            phi=0.98 / (1.0 + np.exp(-x[1])),
            beta_climate=np.exp(x[2]),
            beta_trend=x[3],
            rain_scale_mm=np.exp(x[4]),
        )

    def objective(x):
        p = unpack(x)
        eta = latent_log_intensity(
            temperature,
            rainfall,
            p,
            temp_lag=temp_lag,
            rain_lag=rain_lag,
            initial_log_intensity=float(np.nanmean(y[:12])),
        )
        ok = train_mask & np.isfinite(eta)
        if ok.sum() < 12:
            return 1e30
        resid = y[ok] - eta[ok]
        return float(np.mean(resid * resid))

    x0 = np.array([6.0, 0.0, -2.0, 0.0, np.log(300.0)])
    res = minimize(objective, x0, method="Nelder-Mead", options={"maxiter": 5000})
    return unpack(res.x), res
