"""Re-score the frozen Rahman and Mohammed v2.0.1 point forecasts on common months."""

import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from previous import HERE, T

OUT = HERE / "evidence"
DIGEST = "d0192015151202408c327051298908cbbf02b5ef1bb64c2a94df8bede6fac2ea"
FOLDER = "Dengue_Bangladesh_Zenodo_Deposit_v2.0.1/"
STAGES = {
    "S10": "S10_climate/division_predictions.csv",
    "S15": "S15_extensions/climate_area_division_predictions.csv",
}
MODELS = ["Ridge", "RandomForest", "XGBoost"]
KEY = ["stage", "model", "climate", "h"]
TIME = ["division", "month"]


def extract(path: Path) -> bytes:
    """Read only CSV members, without executing or unpacking third-party code."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected version of external forecast ZIP")
    with ZipFile(path) as z:
        panel = pd.read_csv(
            io.BytesIO(z.read(FOLDER + "02_Analysis_Ready/master_division_panel.csv"))
        )
        panel["t"] = (panel.Year - 2020) * 12 + panel.Month_num - 1
        panel = panel.rename(columns={"Division": "division"})
        records = []
        for stage, file in STAGES.items():
            frame = pd.read_csv(
                io.BytesIO(z.read(FOLDER + "04_Results/" + file)),
                float_precision="round_trip",
            )
            subset = frame.loc[
                frame.t.between(48, 69) & frame.model.isin(MODELS)
            ].copy()
            linked = subset.merge(
                panel[["division", "t", "Infected"]],
                on=["division", "t"],
                how="left",
                validate="m:1",
            )
            if not (linked.Infected == linked.y).all():
                raise ValueError("Prediction targets disagree with the external panel")
            records.append(subset.assign(stage=stage))
    saved = pd.concat(records)[KEY + ["division", "T", "t", "y", "pred"]].sort_values(
        KEY + ["t", "division"]
    )
    return saved.to_csv(index=False, lineterminator="\n").encode()


def aligned() -> pd.DataFrame:
    a = pd.read_csv(OUT / "archived_points.csv", float_precision="round_trip")
    a["month"] = [str(pd.Period("2020-01", freq="M") + int(v)) for v in a.t]
    b = pd.read_csv(T / "points.csv").query("model=='history' and h==1")
    return a.merge(b[TIME + ["actual"]], on=TIME, how="left", validate="m:1")


def scores(d: pd.DataFrame) -> pd.DataFrame:
    """Match weather against the same stage, model, horizon and outcome source."""
    if (
        d.duplicated(KEY + TIME).any()
        or d.isna().any().any()
        or len(d) != 3 * 3 * 8 * 176
        or not d.groupby(KEY).size().eq(176).all()
        or not d.t.between(48, 69).all()
        or not (d.t - d["T"] == d.h).all()
        or not d.h.isin([1, 2, 3]).all()
        or not d.model.isin(MODELS).all()
        or d.groupby(TIME).y.nunique().max() != 1
        or d.groupby(TIME).ngroups != 176
        or not np.isfinite(d[["pred", "actual", "y"]].to_numpy()).all()
        or (d.pred < 0).any()
    ):
        raise ValueError("Invalid target or origin alignment")
    tables = []
    for col, label in [("y", "archive"), ("actual", "study")]:
        a = d.assign(
            sq=(np.log1p(d.pred) - np.log1p(d[col])) ** 2,
            absolute=(d.pred - d[col]).abs(),
        )
        by = a.groupby(KEY + ["division"]).sq.mean()
        result = np.sqrt(by).groupby(level=KEY).mean().rename("macro").reset_index()
        result = result.merge(
            a.groupby(KEY).absolute.mean().rename("mae").reset_index(), on=KEY
        )
        ref = result.query("climate=='none'").drop(columns="climate")
        paired = result.merge(
            ref,
            on=["stage", "model", "h"],
            how="left",
            suffixes=("", "_base"),
            validate="m:1",
        )
        if paired.isna().any().any():
            raise ValueError("Missing history comparator")
        tables.append(
            paired.assign(
                outcome=label,
                delta=paired.macro - paired.macro_base,
                delta_mae=paired.mae - paired.mae_base,
            )
        )
    return pd.concat(tables, ignore_index=True)


def output() -> bytes:
    return (
        scores(aligned())
        .to_csv(index=False, float_format="%.12g", lineterminator="\n")
        .encode()
    )


def check() -> None:
    if output() != (OUT / "matched_scores.csv").read_bytes():
        raise ValueError("Stale external comparison")
    print("Matched all 12,672 archived forecasts and reproduced 144 score rows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, help="Optional local copy of the v2.0.1 Zenodo ZIP"
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Write the score table and, with --source, the selected forecasts",
    )
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.source:
        subset = extract(args.source)
        f = OUT / "archived_points.csv"
        if args.build:
            f.write_bytes(subset)
        if f.read_bytes() != subset:
            raise ValueError("Archived excerpt changed")
    if args.build:
        (OUT / "matched_scores.csv").write_bytes(output())
    check()
