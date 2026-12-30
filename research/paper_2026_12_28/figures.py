"""Article figures. Recomputed from archived per-origin predictions and paired scores."""

from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

HOME = Path(__file__).resolve().parent
INK = "#172e43"
TEAL = "#00776d"
OCHRE = "#bd5125"


def base(ax: Axes) -> None:
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(axis="both", length=0, labelcolor=INK, pad=7, labelsize=10)
    ax.set_axisbelow(True)


def finish(fig: Figure, out: Path, name: str) -> None:
    fig.savefig(out / (name + ".png"), dpi=320, metadata={"Software": "matplotlib"})
    fig.savefig(out / (name + ".svg"), metadata={"Date": None})
    plt.close(fig)


def draw(out: Path) -> None:
    out.mkdir(exist_ok=True, parents=True)
    mpl.rcParams.update({"svg.hashsalt": "bd2026", "font.size": 10, "text.color": INK})
    d = pd.read_csv(HOME / "tables/predictions.csv")
    z = d[(d.source == "forward") & (d.period == "evaluation")]
    by_month = z.groupby(["model", "month"]).prediction.sum().unstack(0)
    actual = z[z.model == "history"].groupby("month").actual.sum()
    x = np.arange(22)
    fig, ax = plt.subplots(figsize=(7.7, 3.52))
    fig.subplots_adjust(left=0.07, right=0.978, top=0.82, bottom=0.16)
    base(ax)
    ax.grid(axis="y", color="#dce4e7")
    ax.axvline(11.5, color="#a8b8bf", linewidth=1)
    for series, label, color, marker, line in [
        (actual, "Reported", INK, "o", "-"),
        (by_month.history, "Admissions history", OCHRE, "^", "--"),
        (by_month.suitability_history, "History + suitability", TEAL, "s", "-"),
    ]:
        ax.plot(
            x,
            series.to_numpy() / 1000,
            label=label,
            color=color,
            marker=marker,
            markersize=4,
            linestyle=line,
            linewidth=1.85,
        )
    ax.set_xticks(
        [0, 3, 6, 9, 12, 15, 18, 21],
        ["Jan 2024", "Apr", "Jul", "Oct", "Jan 2025", "Apr", "Jul", "Oct"],
    )
    ax.set_yticks([0, 10, 20, 30], ["0", "10k", "20k", "30k"])
    ax.set_xlim(-0.2, 21.25)
    ax.set_ylim(-0.5, 34)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=3,
        frameon=False,
        handlelength=2.5,
    )
    finish(fig, out, "trajectory")
    p = pd.read_csv(HOME / "tables/paired.csv")
    p = p[(p.source == "forward") & (p.block == 3)].set_index("model")
    choices = [
        ("weather_history", "Weather"),
        ("suitability_history", "Suitability"),
        ("weather_delayed", "Weather, delayed"),
        ("suitability_delayed", "Suitability, delayed"),
    ]
    fig, ax = plt.subplots(figsize=(7.7, 2.69))
    fig.subplots_adjust(left=0.235, right=0.95, top=0.91, bottom=0.27)
    base(ax)
    ax.grid(axis="x", color="#dee7eb")
    ax.axvline(0, color=INK, linewidth=1.2)
    for i, (model, _) in enumerate(choices):
        row = p.loc[model]
        c = OCHRE if i >= 2 else TEAL
        ax.plot(
            [row.lower, row.upper],
            [i, i],
            marker="|",
            linewidth=2,
            color=c,
            markersize=10,
        )
        ax.scatter(row.delta, i, color=c, s=56, marker="s" if i >= 2 else "o", zorder=5)
    ax.set_yticks(range(4), [v for _, v in choices])
    ax.set_ylim(3.6, -0.6)
    ax.set_xlim(-0.105, 0.203)
    ax.set_xticks([-0.1, -0.05, 0, 0.05, 0.10, 0.15, 0.20])
    ax.set_xlabel(
        "Change in mean division log RMSE relative to history", color=INK, labelpad=8
    )
    finish(fig, out, "paired_changes")


if __name__ == "__main__":
    draw(HOME / "figures")
