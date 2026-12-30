"""Regression and provenance tests for the frozen-model 2026 out-of-sample holdout."""

import hashlib

import numpy as np
import pandas as pd
from holdout_2026 import HOLDOUT, load_extended, verify_inputs
from paper import article, workshop
from previous import HERE

NEW = HERE / "tables"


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


def _val(df: pd.DataFrame, key: tuple[str, str, int], col: str) -> float:
    return float(str(df.at[key, col]))


def test_holdout_tables_and_regime_reversal() -> None:
    pt = pd.read_csv(NEW / "holdout_2026_summary.csv").set_index(
        ["window", "model", "h"]
    )
    dt = pd.read_csv(NEW / "holdout_2026_dist_summary.csv").set_index(
        ["window", "model", "h"]
    )
    # One-month weather advantage reversed in Jan-Nov 2026.
    assert _val(pt, ("jan26_nov26", "history", 1), "macro") < _val(
        pt, ("jan26_nov26", "index", 1), "macro"
    )
    assert _val(pt, ("jan26_nov26", "imputed", 1), "macro") < _val(
        pt, ("jan26_nov26", "index", 1), "macro"
    )
    # Centered ridge beats tuned NB2 on WIS at every lead in 2026.
    for h in (1, 2, 3):
        assert _val(dt, ("jan26_nov26", "centered_history", h), "wis") < _val(
            dt, ("jan26_nov26", "nb_rate_cv_history", h), "wis"
        )
        # 2023 tail explosion is absent once 2023 leaves the calibration window.
        assert _val(dt, ("jan26_nov26", "centered_index", h), "max_q95") < 100000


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
