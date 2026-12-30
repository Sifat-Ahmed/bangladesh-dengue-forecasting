"""Normalize the PLOS S1 weather/dengue XLSX after it has been downloaded.

The code intentionally does not silently guess ambiguous columns.
It recognizes common aliases, reports the raw schema, and stops if a required
field cannot be identified uniquely.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import pandas as pd

ALIASES = {
    "date": [
        r"^date$", r"month.*year", r"year.*month", r"^time$"
    ],
    "temperature_c": [
        r"mean.*temp", r"average.*temp", r"avg.*temp", r"^temperature"
    ],
    "precipitation_mm": [
        r"precip", r"rain"
    ],
    "humidity_pct": [
        r"humidity", r"relative.*humid"
    ],
    "wind_speed": [
        r"wind.*speed"
    ],
    "dengue_cases": [
        r"dengue.*case", r"cases.*dengue", r"^cases$"
    ],
}

def norm_name(x):
    return re.sub(r"[^a-z0-9]+", " ", str(x).strip().lower()).strip()

def identify(columns):
    normalized = {c: norm_name(c) for c in columns}
    mapping = {}
    for target, patterns in ALIASES.items():
        hits = []
        for c, n in normalized.items():
            if any(re.search(p, n) for p in patterns):
                hits.append(c)
        if len(hits) == 1:
            mapping[target] = hits[0]
        elif len(hits) > 1:
            raise ValueError(f"Ambiguous mapping for {target}: {hits}")
    return mapping

def normalize(input_path, output_path):
    sheets = pd.read_excel(input_path, sheet_name=None)
    candidates = []
    for sheet_name, df in sheets.items():
        m = identify(df.columns)
        score = sum(k in m for k in ("temperature_c","precipitation_mm","dengue_cases"))
        candidates.append((score, sheet_name, df, m))
    candidates.sort(key=lambda x: x[0], reverse=True)
    score, sheet_name, df, mapping = candidates[0]
    print("sheet:", sheet_name)
    print("columns:", list(df.columns))
    print("recognized:", mapping)
    required = {"temperature_c","precipitation_mm","dengue_cases"}
    missing = required - set(mapping)
    if missing:
        raise ValueError(
            f"Required columns not uniquely identified: {sorted(missing)}. "
            "Inspect the printed schema and add aliases explicitly."
        )

    ren = {src: tgt for tgt, src in mapping.items()}
    out = df.rename(columns=ren).copy()

    # Prefer a true date column; otherwise preserve year/month columns for manual review.
    keep = [c for c in [
        "date","temperature_c","precipitation_mm","humidity_pct","wind_speed","dengue_cases"
    ] if c in out.columns]
    out = out[keep]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output_path, index=False)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--output", default="data/processed/plos_climate_monthly.csv")
    args = ap.parse_args()
    normalize(args.input, args.output)
