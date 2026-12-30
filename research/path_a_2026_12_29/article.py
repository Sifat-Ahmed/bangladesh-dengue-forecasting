"""Generate all four tables from analysis outputs and check key manuscript claims."""

import re
from typing import cast

import numpy as np
import pandas as pd
from design import FROZEN, HERE

T = HERE / "tables"


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(T / (name + ".csv"))


def table(header: list[str], rows: list[list[str]]) -> str:
    def line(row: list[str]) -> str:
        assert len(row) == len(header)
        return "| " + " | ".join(row) + " |"

    return "\n".join(
        [
            line(header),
            line(["---"] + ["---:"] * (len(header) - 1)),
            *[line(r) for r in rows],
        ]
    )


def content() -> dict[str, str]:
    s = read("summary").set_index(["model", "h"])

    def leads(models: dict[str, str]) -> str:
        rows = [
            [label, *[f"{s.at[(name, h), 'macro']:.3f}" for h in (1, 2, 3)]]
            for name, label in models.items()
        ]
        return table(["Predictors", "1 month", "2 months", "3 months"], rows)

    main = leads(
        {
            "last": "Latest count",
            "annual": "Same month last year",
            "history": "History",
            "weather": "Conventional weather",
            "index": "Suitability",
            "cv_history": "Tuned history",
            "cv_index": "Tuned suitability",
            "older": "Older weather lags",
            "imputed": "Missing weather, seasonal substitute",
            "lag_admit_history": "History with later admission reports",
            "lag_admit_index": "Suitability with later admission reports",
            "year": "2023 indicator with suitability",
        }
    )
    features = leads(
        {
            "aux": "Humidity and wind",
            "linear": "Temperature",
            "thermal": "Thermal function",
            "rawrain": "Rainfall",
            "rain": "Rainfall response",
            "lograin": "Log rainfall",
            "index": "Monthly suitability",
            "daily": "Daily thermal average",
            "distributed": "Three suitability lags",
            "paired": "POWER, single point",
            "headquarters_paired": "ERA5, single location",
            "monthly_paired": "ERA5, district average",
            "monthly_paired_daily": "ERA5, district average, daily thermal",
            "monthly_dtr": "ERA5, district average with DTR",
        }
    )
    years = read("years").set_index(["model", "h", "year"])
    totals = []
    for name, label in [
        ("history", "History"),
        ("weather", "Conventional weather"),
        ("index", "Suitability"),
        ("duan", "Training smear"),
        ("past_smear", "Past forecast smear"),
        ("nb_mean_index", "NB2 climate mean"),
        ("nb_median_index", "NB2 climate median"),
    ]:
        totals.append(
            [
                label,
                f"{s.at[(name, 1), 'total']:,.0f}",
                f"{s.at[(name, 1), 'bias']:+.1f}%",
                *[f"{years.at[(name, 1, j), 'bias']:+.1f}%" for j in (2024, 2025)],
                f"{s.at[(name, 1), 'mae']:,.0f}",
            ]
        )
    q = read("scores").set_index(["model", "h"])
    prob = []
    for h in (1, 2, 3):
        for m, label in [
            ("scaled_history", "Ridge history"),
            ("scaled_index", "Ridge + climate"),
            ("nb_history", "NB2 history"),
            ("nb_index", "NB2 + climate"),
        ]:
            v = q.loc[(m, h), :]
            prob.append(
                [
                    label,
                    str(h),
                    f"{v.wis:,.1f}",
                    f"{v.wis_log:.3f}",
                    f"{v.coverage:.1%}",
                    f"{v.width:,.0f}",
                ]
            )
    refs = (HERE / "references.txt").read_text(encoding="utf8").strip().splitlines()
    return {
        "leads": main,
        "features": features,
        "totals": table(["Model", "Total", "Error", "2024", "2025", "MAE"], totals),
        "distributions": table(
            ["Model", "Lead", "WIS", "Log WIS", "Cover", "Width"], prob
        ),
        "refs1": "\n".join(refs[:10]),
        "refs2": "\n".join(refs[10:]),
    }


def article() -> str:
    body = (HERE / "template.md").read_text(encoding="utf8")
    for key, text in content().items():
        assert body.count("{{" + key + "}}") == 1
        body = body.replace("{{" + key + "}}", text)
    return body


def validate(body: str) -> None:
    if body != article():
        raise ValueError("Manuscript differs from template or computed tables")
    text = body.split("## References")[0]
    refs = {int(m) for m in re.findall(r"^(\d+)\. ", body, flags=re.MULTILINE)}
    citations: set[int] = set()
    for group in re.findall(r"\[([\d,–]+)\]", text):
        for part in group.split(","):
            a, *b = map(int, part.split("–"))
            citations.update(range(a, (b[0] if b else a) + 1))
    if citations != refs or refs != set(range(1, 30)):
        raise ValueError("Reference numbering")
    p = read("points")
    scores = read("summary").set_index(["model", "h"])
    for key, g in p.groupby(["model", "h"]):
        assert len(g) == 176 and not g.duplicated(["month", "division"]).any()
        sq = (np.log1p(g.actual) - np.log1p(g.point)) ** 2
        assert np.isclose(
            np.sqrt(sq.groupby(g.division).mean()).mean(),
            cast(float, scores.at[key, "macro"]),
        )
        assert np.isclose(g.point.sum(), cast(float, scores.at[key, "total"]))
    probs = read("probabilities")
    summary = read("scores").set_index(["model", "h"])
    for key, g in probs.groupby(["model", "h"]):
        intervals = [("q05", "q95", 0.1), ("q10", "q90", 0.2), ("q25", "q75", 0.5)]
        for log in [True, False]:
            x = (
                np.log1p(g[["actual", "q05", "q10", "q25", "q50", "q75", "q90", "q95"]])
                if log
                else g
            )
            assert isinstance(x, pd.DataFrame)
            score = 0.5 * abs(x.actual - x.q50)
            for left, right, alpha in intervals:
                score += (
                    alpha / 2 * (x[right] - x[left])
                    + (x[left] - x.actual).clip(lower=0)
                    + (x.actual - x[right]).clip(lower=0)
                )
            assert np.isclose(
                score.mean() / 3.5,
                cast(float, summary.at[key, "wis_log" if log else "wis"]),
            )
    dhaka = probs.query(
        "model=='scaled_index' and h==3 and month=='2024-08' and division=='Dhaka'"
    ).iloc[0]
    idx = p.query("h==1 and model=='index'")
    peak = idx.query('division=="Dhaka" and month=="2024-10"').iloc[0]
    historic = pd.read_csv(FROZEN / "predictions.csv").query(
        "model=='suitability_history' and period=='evaluation' and source=='forward'"
    )
    factor = ((historic.actual + 1) / (historic.prediction + 1)).mean()
    audit = ((historic.prediction + 1) * factor - 1).sum()
    claims = [dhaka.q95, dhaka.actual, idx.actual.sum(), peak.actual, peak.point, audit]
    for m in ["2024-10", "2025-08"]:
        sample = idx.loc[idx.month == m]
        claims.extend([sample.point.sum(), sample.actual.sum()])
    for val in claims:
        if f"{val:,.0f}" not in text:
            raise ValueError(f"Numerical claim {val}")
    for h in (1, 2, 3):
        assert (idx.month.nunique(), idx.division.nunique()) == (22, 8)
        f = probs.loc[(probs.h == h) & (probs.model == "nb_index")]
        assert len(f) == 176 and (f.q10 <= f.q90).all()


if __name__ == "__main__":
    result = article()
    validate(result)
    (HERE / "manuscript.md").write_text(result, encoding="utf8", newline="\n")
    print(
        "Checked tables, point and interval scores, numerical claims and reference numbering."
    )
