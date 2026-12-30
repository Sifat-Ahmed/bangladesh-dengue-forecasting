"""Synthetic climate-forcing recovery smoke test.

This test checks that the v0.3 climate recursion can recover a useful predictive
signal under data generated from its own assumptions. It is NOT evidence of
real-world Bangladesh accuracy.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from semi_mechanistic_monthly import (
    ClimateBaselineParams,
    fit_gaussian_log_cases,
    latent_log_intensity,
)

rng = np.random.default_rng(20260909)
n = 96
m = np.arange(n)
temperature = 26.5 + 3.2 * np.sin(2 * np.pi * (m - 3) / 12) + rng.normal(0, 0.35, n)
rainfall = np.maximum(
    0, 210.0 + 180.0 * np.sin(2 * np.pi * (m - 5) / 12) + rng.normal(0, 36.0, n)
)

truth = ClimateBaselineParams(
    intercept=7.0,
    phi=0.30,
    beta_climate=0.16,
    beta_trend=0.25,
    rain_scale_mm=330.0,
)
eta = latent_log_intensity(
    temperature,
    rainfall,
    truth,
    temp_lag=1,
    rain_lag=3,
    initial_log_intensity=7.0,
)

cases = np.zeros(n)
ok = np.isfinite(eta)
cases[ok] = np.maximum(0, np.expm1(eta[ok] + rng.normal(0, 0.12, ok.sum())))
train_mask = np.zeros(n, dtype=bool)
train_mask[:72] = True

fit, res = fit_gaussian_log_cases(
    cases, temperature, rainfall, train_mask, temp_lag=1, rain_lag=3
)
pred_eta = latent_log_intensity(
    temperature,
    rainfall,
    fit,
    temp_lag=1,
    rain_lag=3,
    initial_log_intensity=7.0,
)
test = (~train_mask) & np.isfinite(pred_eta)
r = float(np.corrcoef(np.log1p(cases[test]), pred_eta[test])[0, 1])
rmse_log = float(np.sqrt(np.mean((np.log1p(cases[test]) - pred_eta[test]) ** 2)))

summary = pd.DataFrame(
    [
        {
            "optimizer_success": bool(res.success),
            "heldout_log_correlation": r,
            "heldout_log_rmse": rmse_log,
            "truth_phi": truth.phi,
            "fit_phi": fit.phi,
            "truth_beta_climate": truth.beta_climate,
            "fit_beta_climate": fit.beta_climate,
            "truth_rain_scale_mm": truth.rain_scale_mm,
            "fit_rain_scale_mm": fit.rain_scale_mm,
        }
    ]
)
# Tests do not overwrite canonical pipeline artifacts.

# Gate is deliberately about predictive recovery, not exact parameter recovery:
# correlated parameters are expected in this compact recursive model.
# Corrected monthly forcing has less variance than the old mis-scaled kernel.
# Check recovery against known latent truth; retain noisy prediction RMSE.
latent_r = float(np.corrcoef(eta[test], pred_eta[test])[0, 1])
assert np.isfinite(latent_r) and latent_r > 0.9
assert np.isfinite(rmse_log) and rmse_log < 1.0
print(summary.to_string(index=False))
print("synthetic recovery gate passed")
