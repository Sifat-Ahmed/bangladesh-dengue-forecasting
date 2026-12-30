"""Cross-check manuscript tables, key claims and citations against unrounded scores."""

import re
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parent
T = HOME / "tables"
REVIEW = HOME.parent / "review_2026_12_28"


def validate_references(text: str) -> None:
    body, refs = text.split("## References")
    used: set[int] = set()
    for group in re.findall(r"\[([0-9,–-]+)\]", body):
        for part in group.split(","):
            ends = re.split("[-–]", part)
            used.update(range(int(ends[0]), int(ends[-1]) + 1))
    numbers = [int(v) for v in re.findall(r"(?m)^(\d+)\. ", refs)]
    if numbers != list(range(1, len(numbers) + 1)) or used != set(numbers) or not used:
        raise ValueError("Reference sequence or callouts incomplete")


def tab(text: str, number: int) -> list[list[str]]:
    data = text.split(f"**Table {number}.", 1)[1].split("\n\n")[1]
    return [
        [v.strip() for v in row.strip("|").split("|")] for row in data.splitlines()[2:]
    ]


def signed(val: float, digits: int = 3) -> str:
    return f"{val:+.{digits}f}".replace("-", "−")


def require(text: str, expected: str) -> None:
    if expected not in text:
        raise ValueError(f"Missing statement: {expected}")


def check() -> None:
    article = (HOME / "manuscript.md").read_text(encoding="utf8")
    short = (HOME / "AI4DPH.md").read_text(encoding="utf8")
    summary = (
        pd.read_csv(T / "scores.csv").query("source=='forward'").set_index("model")
    )
    rows = pd.read_csv(T / "predictions.csv").query(
        "source=='forward' and period=='evaluation'"
    )
    order = [
        "last_month",
        "last_year",
        "history",
        "weather",
        "weather_history",
        "suitability_history",
        "weather_delayed",
        "suitability_delayed",
    ]
    for text, index, keys in [
        (article, 2, order),
        (short, 1, [k for k in order if k not in {"weather", "weather_delayed"}]),
    ]:
        validate_references(text)
        for line, k in zip(tab(text, index), keys, strict=True):
            r = summary.loc[k]
            if not isinstance(r, pd.Series):
                raise TypeError("Duplicate score")
            expected = [
                f"{r.macro_log_rmse:.3f}",
                f"{r.mae:,.0f}",
                signed(r.bias_pct, 1) + "%",
            ]
            if index == 2:
                expected.extend(
                    [
                        f"{r.coverage:.1%}",
                        f"{r.mean_width:,.0f}",
                        f"{r.interval_score:,.0f}",
                    ]
                )
            if line[1:] != expected:
                raise ValueError(f"Wrong row {k}: {expected}")
    # Independently calculate primary scores from stored predictions.
    for name, g in rows.groupby("model"):
        div = g.assign(sq=(np.log1p(g.actual) - np.log1p(g.prediction)) ** 2).groupby(
            "division"
        )
        score = summary.loc[name]
        np.testing.assert_allclose(
            [
                np.sqrt(div.sq.mean()).mean(),
                (g.actual - g.prediction).abs().mean(),
                (g.prediction.sum() / g.actual.sum() - 1) * 100,
                g.actual.between(g.low, g.high).mean(),
            ],
            [score.macro_log_rmse, score.mae, score.bias_pct, score.coverage],
            atol=1e-8,
        )
    for line in tab(article, 3):
        group = rows.loc[rows.division == line[0]]
        total = group[group.model == "history"].actual.sum()
        results = [f"{total:,.0f}"]
        for k in ("history", "weather_history", "suitability_history"):
            model = group[group.model == k]
            results.append(
                f"{np.mean((np.log1p(model.actual) - np.log1p(model.prediction)) ** 2) ** 0.5:.3f}"
            )
        last = group[group.model == "suitability_history"]
        results.append(f"{(last.prediction - last.actual).abs().mean():,.0f}")
        if line[1:] != results:
            raise ValueError(f"Division error {line[0]} {results}")
    paired = pd.read_csv(REVIEW / "paired_folds.csv")
    for line, family in zip(
        tab(article, 4),
        ["climate_only", "climate_state", "climate_kernel", "climate_kernel_state"],
        strict=True,
    ):
        for i, source in enumerate(["original", "printed_subtotals"], 1):
            e = paired[(paired.source == source) & (paired.family == family)].delta
            if (
                line[i] != f"{signed(e.mean())} ({e.std():.3f})"
                or line[3] != f"{(e < 0).sum()} of 8"
            ):
                raise ValueError(f"Spatial comparison {family}")
    daily = pd.read_csv(REVIEW / "daily_differences.csv")
    for row, (_, diff) in zip(tab(article, 1), daily.head(4).iterrows(), strict=True):
        if row[1:4] != [diff.division, str(diff.original), str(diff.external)]:
            raise ValueError("Daily audit error")
    changes = (
        pd.read_csv(T / "paired.csv")
        .query("source=='forward' and block==3")
        .set_index("model")
    )
    annual = pd.read_csv(T / "years.csv").query(
        "source=='forward' and model=='suitability_history'"
    )
    for text in [article, short]:
        change = changes.loc["suitability_history"]
        if not isinstance(change, pd.Series):
            raise TypeError("Duplicate contrast")
        for val in [change.delta, change.lower, change.upper]:
            require(text, signed(val))
        for bias in annual.bias_pct:
            require(text, f"{abs(bias):.1f}%")
        require(text, f"{changes.loc['suitability_history_switch'].delta:.3f}")
    for m in ["2024-10", "2025-08"]:
        g = rows[(rows.month == m) & (rows.model == "suitability_history")]
        require(article, f"{g.prediction.sum():,.0f}")
        require(article, f"{g.actual.sum():,.0f}")
    require(article, f"{rows[rows.model == 'history'].actual.sum():,.0f}")
    require(article, f"{len(daily):,} differed")
    if len(short.split("## References")[0].split()) > 1000:
        raise ValueError("Word limit exceeded")


if __name__ == "__main__":
    check()
    print(
        "Checked both reference sets, five tables, paired and annual results, and prediction scores."
    )
