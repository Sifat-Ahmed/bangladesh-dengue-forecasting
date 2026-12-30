"""NASA POWER daily climate adapter for central Dhaka.

Source documentation:
https://power.larc.nasa.gov/docs/services/api/temporal/daily/

This is a data-download adapter only. It requests public meteorological data.
"""
from __future__ import annotations
from pathlib import Path
import io
import requests
import pandas as pd

POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"

def fetch_power_daily(
    start="20190101",
    end="20251231",
    latitude=23.8103,
    longitude=90.4125,
    output_path: str | None = None,
):
    params = {
        "parameters": "T2M,RH2M,PRECTOTCORR",
        "community": "AG",
        "longitude": longitude,
        "latitude": latitude,
        "start": start,
        "end": end,
        "format": "CSV",
        "time-standard": "LST",
    }
    r = requests.get(POWER_URL, params=params, timeout=90)
    r.raise_for_status()
    text = r.text

    # POWER CSV includes metadata header lines before the CSV table.
    lines = text.splitlines()
    header_idx = next(i for i, line in enumerate(lines) if line.startswith("YEAR,"))
    df = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])))
    df["date"] = pd.to_datetime(dict(year=df.YEAR, month=df.MO, day=df.DY))
    keep = ["date", "T2M", "RH2M", "PRECTOTCORR"]
    df = df[keep].rename(columns={
        "T2M": "temp_c",
        "RH2M": "relative_humidity_pct",
        "PRECTOTCORR": "precip_mm_day",
    })
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
    return df
