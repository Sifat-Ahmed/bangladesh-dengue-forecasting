"""v0.4-v0.6 reconstructions and fixed-spec exploratory panel contrasts."""

from __future__ import annotations

import json
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from .data import Series, load_national
from .fitting import Spec, fit, metrics, predict

ALPHAS = (0.01, 0.1, 1.0, 10.0, 100.0)
FAMILIES = (
    "seasonal",
    "state_only",
    "climate_only",
    "climate_state",
    "climate_kernel",
    "climate_kernel_state",
)


def save(frame: pd.DataFrame, out: Path, name: str) -> None:
    frame.to_csv(out / name, index=False, float_format="%.12g")


def select(
    series: list[Series], specs: list[Spec], train_end: str, start: str, end: str
) -> tuple[Spec, pd.DataFrame]:
    rows = []
    for spec in specs:
        p = predict(fit(series, train_end, spec), series, start, end)
        rows.append(dict(spec=json.dumps(asdict(spec)), **metrics(p)))
    scores = pd.DataFrame(rows)
    index = int(scores.macro_log_rmse.argmin())
    return specs[index], scores


def panel_reconstruction(panel: list[Series], out: Path) -> None:
    comparison, predictions, tuning, division_scores = [], [], [], []
    for family in FAMILIES:
        lags = (
            list(product((1, 2, 3), (1, 2, 3), (1, 2), (2, 3)))
            if "climate" in family
            else [(1, 1, 1, 2)]
        )
        specs = [Spec(family, alpha=a, lags=lag) for lag in lags for a in ALPHAS]
        chosen, search = select(panel, specs, "2022-12-01", "2023-01-01", "2023-12-01")
        search["family"] = family
        tuning.append(search)
        validation = predict(
            fit(panel, "2022-12-01", chosen), panel, "2023-01-01", "2023-12-01"
        )
        pred = predict(
            fit(panel, "2023-12-01", chosen), panel, "2024-01-01", "2025-10-01"
        )
        comparison.append(
            dict(
                family=family,
                validation_macro_log_rmse=metrics(validation)["macro_log_rmse"],
                selected_spec=json.dumps(asdict(chosen)),
                **{f"test_{k}": v for k, v in metrics(pred).items()},
            )
        )
        pred["family"] = family
        predictions.append(pred)
        for division, group in pred.groupby("division"):
            division_scores.append(
                dict(family=family, division=division, **metrics(group))
            )
    all_pred = pd.concat(predictions)
    save(pd.DataFrame(comparison), out, "real_panel_family_comparison_v0_4.csv")
    save(pd.concat(tuning), out, "panel_tuning_v0_4.csv")
    save(all_pred, out, "panel_predictions_v0_4.csv")
    save(
        all_pred[all_pred.division == "Dhaka"],
        out,
        "dhaka_heldout_predictions_v0_4.csv",
    )
    save(pd.DataFrame(division_scores), out, "climate_state_per_division_v0_4.csv")


def memory_reconstruction(panel: list[Series], out: Path) -> None:
    dhaka = [s for s in panel if s.division == "Dhaka"]
    rows, tuning, predictions = [], [], []
    for family in ("state_only", "memory"):
        specs = [
            Spec(family, alpha=a, decay=d)
            for a in ALPHAS
            for d in ((0.8, 0.9, 0.98) if family == "memory" else (0.9,))
        ]
        chosen, search = select(dhaka, specs, "2023-06-01", "2023-07-01", "2023-12-01")
        tuning.append(search.assign(family=family))
        p = predict(fit(dhaka, "2023-12-01", chosen), dhaka, "2024-01-01", "2025-10-01")
        rows.append(
            dict(
                model=family,
                validation_log_rmse=float(search.macro_log_rmse.min()),
                spec=json.dumps(asdict(chosen)),
                **metrics(p),
            )
        )
        predictions.append(p.assign(family=family))
    specs = [
        Spec("state_only", alpha=a, q=q)
        for a in ALPHAS
        for q in (0.0, 0.01, 0.05, 0.1, 0.25, 0.5)
    ]
    chosen, bounded = select(dhaka, specs, "2023-06-01", "2023-07-01", "2023-12-01")
    bounded["selected"] = bounded.spec == json.dumps(asdict(chosen))
    save(bounded, out, "bounded_memory_identifiability_v0_5.csv")
    save(pd.DataFrame(rows), out, "serotype_memory_gate_v0_5.csv")
    save(pd.concat(tuning), out, "memory_tuning_v0_5.csv")
    save(pd.concat(predictions), out, "memory_predictions_v0_5.csv")


def national_reconstruction(root: Path, out: Path) -> None:
    series = [load_national(root)]
    folds, selected, predictions = [], [], []
    for scenario in (0.0, 0.5, 1.0):
        for family in ("state", "state_switch", "state_switch_shape"):
            candidates = []
            for alpha in ALPHAS:
                spec = Spec(family, alpha=alpha, switch_2025=scenario)
                scores = []
                for year in (2023, 2024, 2025):
                    p = predict(
                        fit(series, f"{year - 1}-12-01", spec),
                        series,
                        f"{year}-01-01",
                        f"{year}-12-01",
                    )
                    row = dict(
                        family=family,
                        scenario_2025=scenario,
                        alpha=alpha,
                        fold=year,
                        **metrics(p),
                    )
                    folds.append(row)
                    scores.append(metrics(p)["log_rmse"])
                candidates.append((float(np.mean(scores)), spec))
            _, chosen = min(candidates, key=lambda item: item[0])
            selected.append(
                {
                    "family": family,
                    "scenario_2025": scenario,
                    "selected_alpha": chosen.alpha,
                }
            )
            # Consumed 2026 observations loaded only after selection. This is a replay.
            extended = [load_national(root, include_2026=True)]
            p = predict(
                fit(series, "2025-12-01", chosen), extended, "2026-01-01", "2026-08-01"
            )
            predictions.append(p.assign(family=family, scenario_2025=scenario))
    fold_frame = pd.DataFrame(folds).merge(
        pd.DataFrame(selected), on=["family", "scenario_2025"]
    )
    save(fold_frame, out, "national_tuning_v0_6.csv")
    chosen_folds = fold_frame[fold_frame.alpha == fold_frame.selected_alpha]
    save(chosen_folds, out, "national_rolling_cv_v0_6.csv")
    paired = chosen_folds[chosen_folds.family != "state"].merge(
        chosen_folds[chosen_folds.family == "state"][
            ["fold", "scenario_2025", "log_rmse"]
        ],
        on=["fold", "scenario_2025"],
        suffixes=("", "_state"),
    )
    paired["delta_log_rmse"] = paired.log_rmse - paired.log_rmse_state
    save(paired, out, "national_cv_paired_v0_6.csv")
    save(
        chosen_folds.groupby(["family", "scenario_2025"])
        .log_rmse.agg(["mean", "std", "median", "min", "max", "count"])
        .reset_index(),
        out,
        "national_cv_spread_v0_6.csv",
    )
    p = pd.concat(predictions)
    save(p, out, "national_2026_predictions_v0_6.csv")
    save(
        pd.DataFrame(
            [
                dict(family=f, scenario_2025=s, **metrics(g))
                for (f, s), g in p.groupby(["family", "scenario_2025"])
            ]
        ),
        out,
        "national_2026_holdout_v0_6.csv",
    )


def panel_switch(panel: list[Series], out: Path) -> None:
    """Frozen-spec contrasts. Do not tune on already-consumed 2024/25 outcomes.

    Spatial folds use other divisions through Dec 2023, with the target's 2022
    history used only to initialize its prediction. This is conditional spatial
    transfer, not a future forecast or entirely unseen-location evaluation.
    """
    rows, predictions = [], []
    for family in FAMILIES:
        for added in (False, True):
            name = family + ("_switch" if added else "")
            spec = Spec(name)
            for division in panel:
                train = [s for s in panel if s.division != division.division]
                model = fit(train, "2023-12-01", spec)
                p = predict(model, [division], "2023-01-01", "2023-12-01")
                rows.append(
                    dict(
                        design="conditional_spatial_2023",
                        fold=division.division,
                        family=family,
                        switch=added,
                        scenario_2025=0.0,
                        identifiable=model.switch_identifiable,
                        **metrics(p),
                    )
                )
                predictions.append(
                    p.assign(
                        design="conditional_spatial_2023",
                        family=name,
                        scenario_2025=0.0,
                    )
                )
            for scenario in (0.0, 0.5, 1.0):
                spec = replace(spec, switch_2025=scenario)
                for year in (2023, 2024, 2025):
                    model = fit(panel, f"{year - 1}-12-01", spec)
                    end = f"{year}-10-01" if year == 2025 else f"{year}-12-01"
                    p = predict(model, panel, f"{year}-01-01", end)
                    rows.append(
                        dict(
                            design="consumed_temporal",
                            fold=str(year),
                            family=family,
                            switch=added,
                            scenario_2025=scenario,
                            identifiable=model.switch_identifiable,
                            **metrics(p),
                        )
                    )
                    predictions.append(
                        p.assign(
                            design="consumed_temporal",
                            family=name,
                            scenario_2025=scenario,
                        )
                    )
    frame = pd.DataFrame(rows)
    save(frame, out, "panel_switch_folds_v0_6_1.csv")
    save(pd.concat(predictions), out, "panel_switch_predictions_v0_6_1.csv")
    save(
        frame.groupby(["design", "family", "switch", "scenario_2025"])
        .macro_log_rmse.agg(["mean", "std", "median", "min", "max", "count"])
        .reset_index(),
        out,
        "panel_switch_spread_v0_6_1.csv",
    )
    keys = ["design", "fold", "family", "scenario_2025"]
    pairs = frame[frame.switch].merge(
        frame[~frame.switch], on=keys, suffixes=("_switch", "_base")
    )
    pairs["delta_log_rmse"] = pairs.macro_log_rmse_switch - pairs.macro_log_rmse_base
    save(
        pairs[keys + ["delta_log_rmse", "identifiable_switch"]],
        out,
        "panel_switch_paired_v0_6_1.csv",
    )
    # No iid row bootstrap: divisions share the same national serotype regime.
    save(
        pairs.groupby(["design", "family", "scenario_2025"])
        .delta_log_rmse.agg(["mean", "std", "median", "min", "max", "count"])
        .reset_index(),
        out,
        "panel_switch_paired_spread_v0_6_1.csv",
    )


def kernel_sensitivity(panel: list[Series], out: Path) -> None:
    rows = []
    for scale, h0 in product((150.0, 300.0, 600.0), (10.0, 30.0, 100.0)):
        spec = Spec("climate_kernel_state", scale=scale, h0=h0)
        p = predict(fit(panel, "2022-12-01", spec), panel, "2023-01-01", "2023-12-01")
        rows.append(
            dict(
                scale_mm_month=scale,
                h0=h0,
                evaluation="2023 development only; no selection",
                **metrics(p),
            )
        )
    save(pd.DataFrame(rows), out, "kernel_sensitivity_v0_6_1.csv")
