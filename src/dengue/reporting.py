"""Deterministic artifacts, provenance and explicit scientific status."""

from __future__ import annotations

import importlib.metadata
import json
import platform
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from climate_mechanism import rain_habitat_candidate, temperature_vectorial_kernel

from .data import sha256
from .experiments import save


def figures(out: Path) -> None:
    for filename, target, title in (
        (
            "benchmark_predictions_2024_2025.csv",
            "benchmark_heldout_2024_2025.png",
            "National historical replay",
        ),
        (
            "dhaka_heldout_predictions_v0_4.csv",
            "dhaka_heldout_real_panel_v0_4.png",
            "Dhaka reconstructed panel models",
        ),
        (
            "national_2026_predictions_v0_6.csv",
            "national_2026_holdout_v0_6.png",
            "National 2026 consumed-test replay; scenario 2025 = 0",
        ),
    ):
        frame = pd.read_csv(out / filename, parse_dates=["date"])
        if "scenario_2025" in frame:
            frame = frame[frame.scenario_2025 == 0]
        fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
        actual = frame.drop_duplicates("date")
        ax.plot(
            actual.date, actual.actual, color="black", label="Observed", linewidth=2
        )
        for family, group in frame.groupby("family"):
            ax.plot(group.date, group.predicted, label=family, alpha=0.8)
        ax.set(title=title, ylabel="Monthly admissions", yscale="symlog")
        ax.legend(fontsize=8)
        fig.savefig(out / target, dpi=150)
        plt.close(fig)
    frame = pd.read_csv(out / "serotype_memory_gate_v0_5.csv")
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.bar(frame.model, frame.log_rmse)
    ax.set(
        ylabel="Historical replay log RMSE",
        title="Reconstructed v0.5 memory comparison",
    )
    fig.savefig(out / "v0_5_gate_log_rmse.png", dpi=150)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    temp, rain = np.linspace(0, 45, 451), np.linspace(0, 1200, 241)
    thermal = np.array([temperature_vectorial_kernel(float(t)) for t in temp])
    axes[0].plot(temp, thermal / thermal.max())
    axes[0].set(xlabel="Temperature (°C)", ylabel="Relative thermal suitability")
    for scale in (150, 300, 600):
        axes[1].plot(
            rain,
            [rain_habitat_candidate(float(r), scale) for r in rain],
            label=f"s={scale} mm/month",
        )
    axes[1].set(
        xlabel="Accumulated rain (mm/month)", ylabel="Candidate habitat (h0=30)"
    )
    axes[1].legend()
    fig.savefig(out / "corrected_kernels_v0_6_1.png", dpi=150)
    plt.close(fig)


def comparison(root: Path, out: Path) -> None:
    """Expose numerical drift rather than imply recovery of missing original code."""
    archive = root / "archive/v0_6/results"
    rows = []
    old = pd.read_csv(archive / "real_panel_family_comparison_v0_4.csv")
    new = pd.read_csv(out / "real_panel_family_comparison_v0_4.csv")
    for _, row in old.iterrows():
        current = new[new.family == row.family].iloc[0]
        rows.append(
            {
                "experiment": "v0.4",
                "family": row.family,
                "metric": "test_macro_log_rmse",
                "archived": row.test_macro_log_rmse,
                "reconstructed": current.test_macro_log_rmse,
                "delta": current.test_macro_log_rmse - row.test_macro_log_rmse,
            }
        )
    old = pd.read_csv(archive / "national_2026_holdout_v0_6.csv")
    new = pd.read_csv(out / "national_2026_holdout_v0_6.csv")
    for _, row in old.iterrows():
        current = new[(new.family == row.family) & (new.scenario_2025 == 0)].iloc[0]
        rows.append(
            {
                "experiment": "v0.6",
                "family": row.family,
                "metric": "2026_log_rmse",
                "archived": row.holdout_log_rmse,
                "reconstructed": current.log_rmse,
                "delta": current.log_rmse - row.holdout_log_rmse,
            }
        )
    save(pd.DataFrame(rows), out, "archive_comparison_v0_6_1.csv")


def manifest(root: Path, out: Path) -> None:
    inputs = sorted((root / "data").rglob("*.csv"))
    sources = sorted((root / "src").rglob("*.py"))
    metadata = {
        "version": "0.6.1",
        "status": "reconstructed development experiments; not exact historical reproduction",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "seed": 20260909,
        "dependencies": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "pandas", "scipy", "matplotlib", "setuptools")
        },
        "inputs": {str(p.relative_to(root)): sha256(p) for p in inputs},
        "code": {str(p.relative_to(root)): sha256(p) for p in sources},
        "outputs": {
            p.name: sha256(p)
            for p in sorted(out.iterdir())
            if p.suffix in (".csv", ".png")
        },
    }
    (out / "manifest.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    status = {
        "status": "EXPLORATORY_RECONSTRUCTION",
        "exact_historical_reproduction": False,
        "interventions_enabled": False,
        "bayesian_v0_7_started": False,
        "independent_validation_passed": False,
        "reason": "Original fit code missing; panel outcomes consumed; national serotype covariate spatially shared; city-point climate verified; admission provenance unresolved",
    }
    for version in ("v0_4", "v0_5", "v0_6"):
        (out / f"gate_decision_{version}.json").write_text(
            json.dumps(status, indent=2), encoding="utf-8"
        )
