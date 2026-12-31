"""Draw the four manuscript figures from the numerical release."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
from previous import DIV, HERE, T

NEW = HERE / "tables"
INK = "#112e43"
BLUE = "#22629a"
TEAL = "#007964"
RED = "#b64c25"
GREY = "#526a79"
PURPLE = "#7449a4"


def style(ax: Axes) -> None:
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#b4c9d0")
    ax.tick_params(length=0, labelsize=8.7, pad=4, colors=GREY)
    ax.grid(axis="y", color="#d7e3e5", lw=0.6)
    ax.set_axisbelow(True)


def save(fig: Figure, out: Path, name: str) -> None:
    fig.savefig(out / (name + ".png"), dpi=300, metadata={"Software": "matplotlib"})
    fig.savefig(out / (name + ".svg"), metadata={"Date": None})
    plt.close(fig)


def trajectories(out: Path) -> None:
    pts = pd.read_csv(T / "points.csv").query("h==1")
    bands = pd.read_csv(T / "probabilities.csv").query("h==1 and model=='scaled_index'")
    fig, axes = plt.subplots(4, 2, figsize=(8.05, 8.2))
    fig.subplots_adjust(
        left=0.095, right=0.985, top=0.89, bottom=0.062, hspace=0.59, wspace=0.25
    )
    t = np.arange(22)
    for i, (div, ax) in enumerate(zip(DIV, axes.flat, strict=True)):
        a = pts.loc[pts.division == div].pivot(
            index="month", columns="model", values="point"
        )
        b = bands.loc[bands.division == div].sort_values("month")
        style(ax)
        ax.set_title(div, loc="left", color=INK, weight="bold", fontsize=10, pad=4)
        ax.fill_between(t, b.q10, b.q90, facecolor="#cde9e1", label="80% interval")
        ax.axvline(11.5, color="#839ca4", lw=0.7, ls=":")
        ax.plot(
            t,
            b.actual,
            color=INK,
            lw=1.7,
            marker="o",
            ms=2.7,
            label="Reported",
            zorder=5,
        )
        for key, color, line, label in [
            ("history", BLUE, "--", "History"),
            ("weather", PURPLE, ":", "Weather"),
            ("year", RED, "-.", "2023 indicator"),
            ("index", TEAL, "-", "Suitability"),
        ]:
            ax.plot(t, a[key], lw=1.3, ls=line, color=color, label=label)
        ax.set_ylim(bottom=0)
        ax.set_xlim(0, 21)
        ax.set_xticks([0, 6, 12, 18, 21], ["Jan 24", "Jul", "Jan 25", "Jul", "Oct"])
        ax.yaxis.set_major_locator(MaxNLocator(4, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    handles, labels = axes[0, 0].get_legend_handles_labels()
    order = [1, 2, 3, 5, 4, 0]
    fig.legend(
        [handles[i] for i in order],
        [labels[i] for i in order],
        loc="upper center",
        ncol=3,
        frameon=False,
        fontsize=9.3,
        columnspacing=2,
    )
    save(fig, out, "trajectories")


def paired_plot(out: Path) -> None:
    df = pd.read_csv(T / "paired.csv").query("length==3")
    fig, ax = plt.subplots(figsize=(8, 4.55))
    fig.subplots_adjust(left=0.36, right=0.97, bottom=0.14, top=0.86)
    models = [
        ("index", "history", "Suitability vs history"),
        ("weather", "history", "Weather vs history"),
        ("cv_index", "cv_history", "Tuned suitability vs tuned history"),
        ("daily", "index", "Daily vs monthly temperature"),
        ("monthly_paired", "headquarters_paired", "ERA5 districts vs one location"),
        ("year", "index", "2023 indicator vs suitability"),
        ("nb_mean_index", "nb_mean_history", "NB2 suitability vs NB2 history"),
    ]
    yy = np.arange(len(models))[::-1]
    style(ax)
    for y in yy:
        ax.axhline(y, color="#dce5e8", lw=0.55)
    ax.axvline(0, ls="--", lw=1, color=INK)
    for h, color, mark in [(1, TEAL, "o"), (2, BLUE, "s"), (3, RED, "^")]:
        rows = (
            df.loc[df.h == h]
            .set_index(["model", "base"])
            .loc[[(m, b) for m, b, _ in models]]
        )
        y = yy + (2 - h) * 0.22
        ax.hlines(y, rows.lower, rows.upper, color=color, lw=1.4)
        ax.scatter(
            rows.delta,
            y,
            color=color,
            marker=mark,
            label=f"{h} month" + ("s" if h > 1 else ""),
            s=26,
            zorder=3,
        )
    ax.set_yticks(yy, [s for _, _, s in models])
    ax.set_xlabel("Change in mean division log RMSE", fontsize=10, color=INK)
    ax.legend(
        frameon=False,
        ncol=3,
        fontsize=9,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.015),
    )
    save(fig, out, "paired")


def calibration_plot(out: Path) -> None:
    d = pd.read_csv(NEW / "predictions.csv")
    fig, axes = plt.subplots(4, 3, figsize=(8.1, 6.35))
    fig.subplots_adjust(
        left=0.09, right=0.99, top=0.91, bottom=0.065, wspace=0.18, hspace=0.68
    )
    for row, (key, label, c) in enumerate(
        [
            ("scaled_index", "Scaled residual ranks", TEAL),
            ("centered_index", "Centered residual ranks", PURPLE),
            ("raw1_index", "NB2 plug-in PIT", BLUE),
            ("raw1_laplace_index", "NB2 Laplace PIT", "#99612b"),
        ]
    ):
        for col, h in enumerate([1, 2, 3]):
            ax = axes[row, col]
            style(ax)
            sample = d.loc[(d.h == h) & (d.model == key), "pit"]
            ax.hist(
                sample,
                bins=np.linspace(0, 1, 11),
                color=c,
                rwidth=0.92,
                weights=np.ones(len(sample)) / len(sample) * 100,
            )
            ax.axhline(10, color=RED, lw=1.2, ls="--")
            ax.set_xlim(0, 1)
            ax.set_xticks([0, 0.5, 1])
            ax.set_ylim(0, 32)
            ax.set_yticks([0, 10, 20, 30])
            ax.set_title(label, fontsize=9, color=INK, pad=5)
            if col == 0:
                ax.set_ylabel("Share (%)", fontsize=9, color=GREY)
            if row == 0:
                ax.text(
                    0.5,
                    1.3,
                    f"{h} month" + ("s" if h > 1 else ""),
                    transform=ax.transAxes,
                    ha="center",
                    color=INK,
                    fontsize=10,
                    fontweight="bold",
                )
    save(fig, out, "calibration")


def holdout_plot(out: Path) -> None:
    pts = pd.read_csv(NEW / "holdout_2026_points.csv").query(
        "h==1 and month>='2026-01'"
    )
    dst = pd.read_csv(NEW / "holdout_2026_dist.csv").query("h==1 and month>='2026-01'")
    bands = dst.query("model=='centered_history'")
    nb = dst.query("model=='nb_rate_cv_index'")
    fig, axes = plt.subplots(4, 2, figsize=(8.05, 8.2))
    fig.subplots_adjust(
        left=0.095, right=0.985, top=0.89, bottom=0.062, hspace=0.59, wspace=0.25
    )
    t = np.arange(11)
    for div, ax in zip(DIV, axes.flat, strict=True):
        a = pts.loc[pts.division == div].pivot(
            index="month", columns="model", values="point"
        )
        b = bands.loc[bands.division == div].sort_values("month")
        n = nb.loc[nb.division == div].sort_values("month")
        style(ax)
        ax.set_title(div, loc="left", color=INK, weight="bold", fontsize=10, pad=4)
        ax.fill_between(t, b.q10, b.q90, facecolor="#cde9e1", label="80% interval")
        ax.axvline(7.5, color="#839ca4", lw=0.7, ls=":")
        ax.plot(
            t,
            b.actual,
            color=INK,
            lw=1.7,
            marker="o",
            ms=2.7,
            label="Reported",
            zorder=5,
        )
        for key, color, line, label in [
            ("history", BLUE, "--", "History"),
            ("index", TEAL, "-", "Suitability"),
            ("cv_index", PURPLE, ":", "Tuned suitability"),
        ]:
            ax.plot(t, a[key], lw=1.3, ls=line, color=color, label=label)
        ax.plot(
            t, n.point, lw=1.3, ls="-.", color=RED, label="NB2 rate + climate (tuned)"
        )
        ax.set_ylim(bottom=0)
        ax.set_xlim(0, 10)
        ax.set_xticks([0, 3, 6, 8, 10], ["Jan 26", "Apr", "Jul", "Sep", "Nov"])
        ax.yaxis.set_major_locator(MaxNLocator(4, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    handles, labels = axes[0, 0].get_legend_handles_labels()
    order = [1, 2, 3, 4, 5, 0]
    fig.legend(
        [handles[i] for i in order],
        [labels[i] for i in order],
        loc="upper center",
        ncol=3,
        frameon=False,
        fontsize=9.3,
        columnspacing=2,
    )
    save(fig, out, "holdout_2026")


def draw(out: Path) -> None:
    out.mkdir(exist_ok=True, parents=True)
    with plt.rc_context(
        {"svg.hashsalt": "admissions-20261229", "font.family": "DejaVu Sans"}
    ):
        trajectories(out)
        paired_plot(out)
        calibration_plot(out)
        holdout_plot(out)


if __name__ == "__main__":
    draw(HERE / "figures")
