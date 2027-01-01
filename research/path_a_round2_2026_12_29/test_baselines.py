"""Unit and parity tests for fair origin-available simple forecasting baselines."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from baselines import (
    BASELINE_NAMES,
    build_baseline_predictions,
    climatology_log,
    climatology_mean,
    persistence,
    seasonal_naive,
)
from previous import T


def test_no_lookahead_leakage_across_all_baselines() -> None:
    """Perturbing observations strictly after origin t - h must not alter forecast at t."""
    rng = np.random.default_rng(42)
    y = rng.integers(0, 500, size=(59, 8)).astype(float)
    y[3, 0] = 0.0  # ensure zero counts are exercised cleanly
    y[15, 0] = 0.0

    for h in (1, 2, 3):
        orig = build_baseline_predictions(y, h)
        for target_t in (24, 35, 48, 58):
            origin = target_t - h
            y_perturbed = y.copy()
            y_perturbed[origin + 1 :] = 999_999.0
            pert = build_baseline_predictions(y_perturbed, h)
            for name in BASELINE_NAMES:
                np.testing.assert_allclose(
                    pert[name][target_t],
                    orig[name][target_t],
                    rtol=0.0,
                    atol=0.0,
                    err_msg=f"Lookahead leakage detected in {name} at h={h}, t={target_t}",
                )


def test_exact_formulas_and_zero_handling() -> None:
    """Verify exact closed-form behavior of persistence, seasonal-naive, and climatology."""
    y = np.zeros((36, 2), dtype=float)
    # January observations (indices 0, 12, 24)
    y[0] = [0.0, 10.0]
    y[12] = [9.0, 90.0]
    y[24] = [100.0, 200.0]

    np.testing.assert_allclose(persistence(y, 1)[1], y[0])
    np.testing.assert_allclose(seasonal_naive(y, 2)[24], y[12])

    # Target t = 24 (Jan 2024), prior same-month indices <= 24 - h are {0, 12}.
    clim_log = climatology_log(y, 1)[24]
    expected_log = np.expm1(0.5 * (np.log1p(y[0]) + np.log1p(y[12])))
    np.testing.assert_allclose(clim_log, expected_log, atol=1e-12)

    clim_mean = climatology_mean(y, 3)[24]
    expected_mean = 0.5 * (y[0] + y[12])
    np.testing.assert_allclose(clim_mean, expected_mean, atol=1e-12)


def test_generated_baseline_tables_match_existing_frozen_series() -> None:
    """Generated baseline CSVs must match existing persistence, seasonal-naive, and ridge rows."""
    base = pd.read_csv(HERE / "tables" / "r2_simple_baselines.csv")
    paired = pd.read_csv(HERE / "tables" / "r2_simple_baselines_paired.csv")
    dev_sum = pd.read_csv(T / "summary.csv")
    ext_sum = pd.read_csv(HERE / "tables" / "holdout_2026_summary.csv")
    ext_dist = pd.read_csv(HERE / "tables" / "holdout_2026_dist_summary.csv")

    assert len(base) == 2 * 3 * (len(BASELINE_NAMES) + 2)
    assert len(paired) == 2 * 3 * len(BASELINE_NAMES) * 3

    for h in (1, 2, 3):
        # Match development persistence ('last') and seasonal-naive ('annual') exactly.
        for bname, old_name in (
            ("persistence", "last"),
            ("seasonal_naive", "annual"),
            ("ridge_history", "history"),
            ("ridge_suitability", "index"),
        ):
            r_new = base[
                (base.window == "dev_2024_2025") & (base.h == h) & (base.model == bname)
            ].iloc[0]
            r_old = dev_sum[(dev_sum.h == h) & (dev_sum.model == old_name)].iloc[0]
            np.testing.assert_allclose(r_new.log_rmse, r_old.macro, atol=1e-10)
            np.testing.assert_allclose(r_new.mae, r_old.mae, atol=1e-10)

            r_new26 = base[
                (base.window == "jan_nov_2026") & (base.h == h) & (base.model == bname)
            ].iloc[0]
            r_old26 = ext_sum[
                (ext_sum.window == "jan26_nov26")
                & (ext_sum.h == h)
                & (ext_sum.model == old_name)
            ].iloc[0]
            np.testing.assert_allclose(r_new26.log_rmse, r_old26.macro, atol=1e-10)
            np.testing.assert_allclose(r_new26.mae, r_old26.mae, atol=1e-10)

        # Centered WIS of ridge_history in 2026 must match holdout_2026_dist_summary exactly.
        r_h26 = base[
            (base.window == "jan_nov_2026")
            & (base.h == h)
            & (base.model == "ridge_history")
        ].iloc[0]
        d_h26 = ext_dist[
            (ext_dist.window == "jan26_nov26")
            & (ext_dist.h == h)
            & (ext_dist.model == "centered_history")
        ].iloc[0]
        np.testing.assert_allclose(r_h26.wis, d_h26.wis, atol=1e-10)
        np.testing.assert_allclose(r_h26.wis_log, d_h26.wis_log, atol=1e-10)
        np.testing.assert_allclose(r_h26.coverage, d_h26.coverage, atol=1e-10)
