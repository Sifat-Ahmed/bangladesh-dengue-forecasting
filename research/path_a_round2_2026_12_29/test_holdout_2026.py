"""Regression and provenance tests for the 2026 holdout and Reviewer-2 diagnostics."""

import hashlib

import numpy as np
import pandas as pd
from holdout_2026 import HOLDOUT, load_extended, verify_inputs
from paper import article, workshop
from previous import HERE, wis

NEW = HERE / "tables"


def _val(df: pd.DataFrame, key: tuple[str, str, int], col: str) -> float:
    return float(str(df.at[key, col]))


def test_holdout_inputs_and_overlap() -> None:
    verify_inputs()
    p_power = load_extended("power")
    p_era5 = load_extended("monthly")
    assert p_power.y.shape == (59, 8)
    assert p_era5.y.shape == (59, 8)
    np.testing.assert_array_equal(p_power.y, p_era5.y)
    assert int(p_power.y[48:59].sum()) == 181620
    assert int(p_power.y[56:59].sum()) == 145774
    assert (HOLDOUT / "hashes.json").is_file()


def test_holdout_quantiles_reproduce_wis_directly() -> None:
    dst = pd.read_csv(NEW / "holdout_2026_dist.csv")
    q_cols = ["q05", "q10", "q25", "q50", "q75", "q90", "q95"]
    for col in q_cols:
        assert col in dst.columns
    recomputed = wis(
        dst["actual"].to_numpy(float),
        dst[q_cols].to_numpy(float),
        log=False,
    )
    np.testing.assert_allclose(
        recomputed, dst["wis"].to_numpy(float), rtol=1e-9, atol=1e-9
    )


def test_holdout_tables_choices_and_diagnostics() -> None:
    pt = pd.read_csv(NEW / "holdout_2026_summary.csv").set_index(
        ["window", "model", "h"]
    )
    dt = pd.read_csv(NEW / "holdout_2026_dist_summary.csv").set_index(
        ["window", "model", "h"]
    )
    # Primary fixed-ridge suitability contrast reversed in Jan-Nov 2026.
    assert _val(pt, ("jan26_nov26", "history", 1), "macro") < _val(
        pt, ("jan26_nov26", "index", 1), "macro"
    )
    # Centered ridge beats tuned NB2 on WIS at every lead in 2026.
    for h in (1, 2, 3):
        assert _val(dt, ("jan26_nov26", "centered_history", h), "wis") < _val(
            dt, ("jan26_nov26", "nb_rate_cv_history", h), "wis"
        )
        assert _val(dt, ("jan26_nov26", "centered_index", h), "max_q95") < 100000

    # Verify rolling penalty selection path for cv_history during Sep-Nov 2026.
    chc = pd.read_csv(NEW / "holdout_2026_choices.csv")
    sep_hist = chc[(chc.model == "cv_history") & (chc.month >= "2026-09")].sort_values(
        ["h", "month"]
    )
    assert sep_hist[sep_hist.h == 1]["penalty"].tolist() == [10, 10, 10]
    assert sep_hist[sep_hist.h == 2]["penalty"].tolist() == [100, 100, 10]
    assert sep_hist[sep_hist.h == 3]["penalty"].tolist() == [100, 100, 100]

    # Verify division burden ranking: Rajshahi is #5 (14,450), Mymensingh is #6 (9,247).
    div26 = pd.read_csv(NEW / "r2_division_2026.csv").set_index("division")
    assert int(str(div26.at["Rajshahi", "burden_rank"])) == 5
    assert int(str(div26.at["Mymensingh", "burden_rank"])) == 6
    assert float(str(div26.at["Rajshahi", "delta_log_rmse"])) < 0

    # Verify 1-month 2026 calibration sign reversal on identical ridge point forecasts.
    cal26 = pd.read_csv(NEW / "r2_calibration_monthly_2026.csv").set_index("month")
    assert float(str(cal26.at["MEAN_2026", "weather_change_uncentered"])) < -30.0
    assert float(str(cal26.at["MEAN_2026", "weather_change_centered"])) > 10.0

    # Verify WIS component decomposition & leave-one-unit sign stability.
    comp = pd.read_csv(NEW / "r2_wis_components_2026.csv").set_index("model")
    for m_key in (
        "centered_history",
        "centered_index",
        "scaled_history",
        "scaled_index",
    ):
        total = (
            float(str(comp.at[m_key, "median_term"]))
            + float(str(comp.at[m_key, "width_term"]))
            + float(str(comp.at[m_key, "overforecast"]))
            + float(str(comp.at[m_key, "underforecast"]))
        )
        np.testing.assert_allclose(
            total, float(str(comp.at[m_key, "wis"])), rtol=1e-9, atol=1e-9
        )
    assert np.isclose(
        float(str(comp.at["difference", "median_term"])), 22.61, atol=0.02
    )
    assert np.isclose(
        float(str(comp.at["difference", "underforecast"])), 19.96, atol=0.02
    )
    assert float(str(comp.at["scaled_delta", "wis_log"])) > 0
    assert float(str(comp.at["centered_delta", "wis_log"])) > 0

    sens = pd.read_csv(NEW / "r2_calibration_sensitivity_2026.csv")
    assert len(sens) == 11 + 8
    assert (sens["uncentered_delta"] < 0).all()
    assert (sens["centered_delta"] > 0).all()

    # Verify Round-3 all-leads centering, 10-window residual sensitivity, and circular resampling.
    all_c = pd.read_csv(NEW / "r2_centering_all_leads.csv")
    primary6 = all_c[all_c["window"].isin({"dev_2024_2025", "jan_nov_2026"})]
    assert len(primary6) == 6
    sign_flips = (primary6["uncentered"] * primary6["centered"] < 0).sum()
    assert int(sign_flips) == 1

    rw = pd.read_csv(NEW / "r2_residual_windows_2026.csv")
    assert len(rw) == 10
    assert (rw["uncentered"] < 0).all()
    assert (rw["centered"] > 0).all()

    rs = pd.read_csv(NEW / "r2_resampling_sensitivity.csv")
    circ6 = rs[
        (rs["section"] == "between_period_circular")
        & (rs["length"] == 6)
        & (rs["circular"])
    ]
    assert (circ6["lower"] < 0).all() and (circ6["upper"] > 0).all()
    ex = rs[
        (rs["section"] == "exact_wis_2026") & (rs["label"] == "change_nonwrap")
    ].iloc[0]
    assert int(ex["ordered_draws"]) == 6561
    assert np.isclose(float(ex["resample_mean"]), 37.09, atol=0.05)

    # Verify full-year 2025 exceeds full-year 2024 (102,861 > 101,214).
    mw = pd.read_csv(NEW / "r2_matched_windows.csv")
    y24 = float(
        mw[(mw.section == "matched_window") & (mw.window == "full_2024") & (mw.h == 1)][
            "admissions"
        ].iloc[0]
    )
    y25 = float(
        mw[(mw.section == "matched_window") & (mw.window == "full_2025") & (mw.h == 1)][
            "admissions"
        ].iloc[0]
    )
    assert int(y24) == 101214 and int(y25) == 102861

    # Verify same-target Oct 2024-Oct 2025 2023-exclusion lowers 3m centered history WIS below NB2.
    cm = pd.read_csv(NEW / "r2_calibration_mechanism.csv")
    w_in = float(
        cm[
            (cm.window == "oct24_oct25")
            & (cm.h == 3)
            & (cm.model == "centered_history")
            & (cm.rule == "with_2023")
        ]["wis"].iloc[0]
    )
    w_ex = float(
        cm[
            (cm.window == "oct24_oct25")
            & (cm.h == 3)
            & (cm.model == "centered_history")
            & (cm.rule == "excl_2023")
        ]["wis"].iloc[0]
    )
    w_nb = float(
        cm[
            (cm.window == "oct24_oct25")
            & (cm.h == 3)
            & (cm.model == "nb_rate_cv_history")
        ]["wis"].iloc[0]
    )
    assert w_ex < w_nb < w_in


def test_holdout_in_journal_only_and_workshop_unchanged() -> None:
    body = article()
    short = workshop()
    assert "Table 8." in body and "Figure 4." in body
    assert "181,620" in body and "145,774" in body
    assert "holdout_2026.png" in body
    assert "181,620" not in short and "Table 8." not in short
    assert (
        hashlib.sha256((HERE / "AI4DPH.pdf").read_bytes()).hexdigest()
        == "eb7285043282f7d679c10a41edaa1b438936876442ee58ce6e65d34b1b06c4ab"
    )
