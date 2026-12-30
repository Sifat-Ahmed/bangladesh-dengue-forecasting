"""Held-out validation gate for the real climate-forced model.

Run only after a validated climate CSV has been created.
The code does not silently fall back to synthetic climate.
"""
from __future__ import annotations
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from semi_mechanistic_monthly import fit_gaussian_log_cases, latent_log_intensity

CASES = ROOT/"data"/"dengue_monthly_bangladesh_2019_2025_vetted.csv"
CLIMATE = ROOT/"data"/"processed"/"plos_climate_monthly.csv"

FOURIER_BENCHMARK_R = 0.775900
FOURIER_BENCHMARK_RMSE = 20049.389645

def main():
    if not CLIMATE.exists():
        raise FileNotFoundError(
            f"{CLIMATE} not found. Run scripts/fetch_plos_climate_supplement.py "
            "and scripts/normalize_plos_climate.py first. No synthetic fallback is permitted."
        )

    cases = pd.read_csv(CASES)
    clim = pd.read_csv(CLIMATE)

    # Require explicit year/month columns after normalization or derive from date.
    if "date" in clim.columns:
        dt = pd.to_datetime(clim["date"])
        clim["year"] = dt.dt.year
        clim["month_num"] = dt.dt.month
    if not {"year","month_num"}.issubset(clim.columns):
        raise ValueError("Climate file must contain date or year/month_num.")

    merged = cases.merge(clim, on=["year","month_num"], how="inner")
    merged = merged.sort_values(["year","month_num"]).reset_index(drop=True)

    required = {"temperature_c","precipitation_mm","admitted_cases"}
    missing = required - set(merged.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    train = merged["year"].to_numpy() <= 2023
    held = merged["year"].to_numpy() >= 2024

    fit, opt = fit_gaussian_log_cases(
        merged["admitted_cases"],
        merged["temperature_c"],
        merged["precipitation_mm"],
        train,
    )
    eta = latent_log_intensity(
        merged["temperature_c"],
        merged["precipitation_mm"],
        fit,
        initial_log_intensity=float(np.log1p(merged.loc[train,"admitted_cases"]).mean()),
    )
    pred = np.maximum(0, np.expm1(eta))
    ok = held & np.isfinite(pred)

    y = merged.loc[ok, "admitted_cases"].to_numpy(float)
    p = pred[ok]
    r = float(np.corrcoef(y,p)[0,1])
    rmse = float(np.sqrt(np.mean((y-p)**2)))

    out = pd.DataFrame([{
        "heldout_r":r,
        "heldout_rmse":rmse,
        "beats_fourier_r": r > FOURIER_BENCHMARK_R,
        "beats_fourier_rmse": rmse < FOURIER_BENCHMARK_RMSE,
        "optimizer_success": bool(opt.success),
    }])
    out.to_csv(ROOT/"results"/"real_climate_gate_v0_3.csv", index=False)
    print(out.to_string(index=False))

if __name__ == "__main__":
    main()
