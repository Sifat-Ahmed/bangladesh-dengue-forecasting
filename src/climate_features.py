"""Climate feature engineering for monthly dengue calibration."""
from __future__ import annotations
import pandas as pd

def monthly_climate_features(daily: pd.DataFrame) -> pd.DataFrame:
    x = daily.copy().sort_values("date")
    x["date"] = pd.to_datetime(x["date"])
    x["year"] = x.date.dt.year
    x["month_num"] = x.date.dt.month

    m = x.groupby(["year","month_num"], as_index=False).agg(
        temp_mean_c=("temp_c","mean"),
        rh_mean_pct=("relative_humidity_pct","mean"),
        rain_total_mm=("precip_mm_day","sum"),
        rain_days=("precip_mm_day", lambda s: (s >= 1.0).sum()),
    )
    for lag in (1,2):
        for c in ("temp_mean_c","rh_mean_pct","rain_total_mm","rain_days"):
            m[f"{c}_lag{lag}"] = m[c].shift(lag)
    return m
