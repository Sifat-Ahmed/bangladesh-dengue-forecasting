"""Independently verify provisional climate values against saved NASA responses.

Candidate city points identify matching grid values, not original request coordinates
or division-wide spatial averages. This audit never refits outcome models.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

POINTS = {
    "Dhaka": (23.8103, 90.4125),
    "Barishal": (22.7010, 90.3535),
    "Chattogram": (22.3569, 91.7832),
    "Khulna": (22.8456, 89.5403),
    "Mymensingh": (24.7471, 90.4203),
    "Rajshahi": (24.3745, 88.6042),
    "Rangpur": (25.7439, 89.2752),
    "Sylhet": (24.8949, 91.8687),
}
PARAMETERS = {
    "T2M": "Daily Temperatures (°C)TA",
    "RH2M": "Relative Humidity (%)RHA",
    "PRECTOTCORR": "Rainfall (mm) RA",
    "WS2M": "Wind velocity (m/s)WSA",
}


def normalize(path: Path) -> pd.DataFrame:
    """Reject absent days, unexpected units and NASA missing-value sentinels."""
    data = json.loads(path.read_text(encoding="utf-8"))
    expected_units = {"T2M": "C", "RH2M": "%", "PRECTOTCORR": "mm/day", "WS2M": "m/s"}
    for parameter, units in expected_units.items():
        if data["parameters"][parameter]["units"] != units:
            raise ValueError(f"Unexpected unit: {parameter}")
    frame = pd.DataFrame(data["properties"]["parameter"])[list(PARAMETERS)]
    frame.index = pd.to_datetime(frame.index, format="%Y%m%d")
    frame = frame.sort_index()
    dates = pd.date_range("2018-01-01", "2025-10-31", freq="D")
    if not frame.index.equals(dates):
        raise ValueError("Unexpected date coverage")
    if (
        not np.isfinite(frame.to_numpy()).all()
        or (frame == data["header"]["fill_value"]).any().any()
    ):
        raise ValueError("Missing/nonfinite climate observations")
    frame.index.name = "date"
    return frame


def audit(root: Path, fetch: bool = False) -> pd.DataFrame:
    out = root / "research/source_audit"
    out.mkdir(parents=True, exist_ok=True)
    lock = json.loads(
        (root / "config/power_input_hashes.json").read_text(encoding="utf-8")
    )
    rows = []
    for division, (lat, lon) in POINTS.items():
        path = out / f"power_{division.lower()}_2018_2025.json"
        request_path = out / f"power_{division.lower()}_request.json"
        params = {
            "parameters": ",".join(PARAMETERS),
            "community": "AG",
            "longitude": lon,
            "latitude": lat,
            "start": "20180101",
            "end": "20251031",
            "format": "JSON",
            "time-standard": "LST",
        }
        url = (
            "https://power.larc.nasa.gov/api/temporal/daily/point?"
            + urllib.parse.urlencode(params)
        )
        if not path.exists():
            if not fetch:
                raise FileNotFoundError(
                    f"Missing saved NASA response: {path}; use --fetch"
                )
            with urllib.request.urlopen(url, timeout=50) as response:
                payload = response.read()
            # Validate JSON before preserving it as a response.
            json.loads(payload)
            path.write_bytes(payload)
            request_path.write_text(
                json.dumps(
                    {
                        "url": url,
                        "retrieved_utc": datetime.now(UTC).isoformat(),
                        "coordinate_basis": "Declared candidate city point; matching grid values do not establish original exact coordinates",
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        if hashlib.sha256(path.read_bytes()).hexdigest() != lock[path.name]:
            raise ValueError(f"Primary source hash mismatch: {path.name}")
        fresh = normalize(path)
        fresh.to_csv(
            out / f"power_{division.lower()}_2018_2025.csv", float_format="%.8g"
        )
        old = pd.read_csv(
            root / f"data/raw/nasa_{division.lower()}_daily.csv", parse_dates=["date"]
        ).set_index("date")
        if old.index.has_duplicates or not old.index.isin(fresh.index).all():
            raise ValueError(f"Invalid overlap dates: {division}")
        for parameter, column in PARAMETERS.items():
            delta = fresh.loc[old.index, parameter].to_numpy() - old[column].to_numpy()
            rows.append(
                {
                    "division": division,
                    "parameter": parameter,
                    "latitude": lat,
                    "longitude": lon,
                    "n_overlap_days": len(delta),
                    "max_absolute_difference": float(np.abs(delta).max()),
                    "rmse_difference": float(np.sqrt(np.mean(delta**2))),
                    "exact_match": bool(
                        np.array_equal(
                            fresh.loc[old.index, parameter].to_numpy(),
                            old[column].to_numpy(),
                        )
                    ),
                    "response_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                }
            )
        print(f"Verified {division}", flush=True)
    result = pd.DataFrame(rows)
    result.to_csv(out / "power_comparison.csv", index=False, float_format="%.12g")
    hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out.glob("power_*.json"))
        if p.name != "power_hashes.json"
    }
    (out / "power_hashes.json").write_text(
        json.dumps(hashes, indent=2), encoding="utf-8"
    )
    return result


def reconcile_cases(root: Path) -> None:
    """Expose surveillance discrepancies without silently reconciling counts."""
    panel = pd.read_csv(root / "data/raw/panel.csv")
    panel["date"] = pd.to_datetime(panel.year_month)
    national = pd.read_csv(root / "data/dengue_monthly_bangladesh_2019_2025_vetted.csv")
    national["date"] = pd.to_datetime(
        {"year": national.year, "month": national.month_num, "day": 1}
    )
    comparison = (
        panel.groupby("date")
        .Patients.sum()
        .rename("panel_admissions")
        .to_frame()
        .join(national.set_index("date").admitted_cases.rename("national_admissions"))
    )
    comparison["difference"] = (
        comparison.panel_admissions - comparison.national_admissions
    )
    out = root / "research/source_audit"
    comparison.to_csv(out / "panel_national_reconciliation.csv")
    comparison.groupby(pd.DatetimeIndex(comparison.index).year).sum().to_csv(
        out / "panel_national_reconciliation_annual.csv"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    print(audit(args.root.resolve(), args.fetch).to_string(index=False))
    reconcile_cases(args.root.resolve())


if __name__ == "__main__":
    main()
