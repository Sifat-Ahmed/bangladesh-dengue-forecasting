"""Generate all eight tables from analysis outputs and check key manuscript claims."""

from typing import cast

import numpy as np
import pandas as pd
from literature import changes, check_references, short_refs
from previous import FROZEN, HERE, T

NEW = HERE / "tables"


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
    updated = pd.read_csv(NEW / "scores.csv").set_index(["model", "h"])
    counts = []
    for method, label in [
        ("raw1", "Counts, 1"),
        ("shifted1", "Shifted rate, 1"),
        ("rate1", "Rate, 1"),
        ("rate10", "Rate, 10"),
        ("rate100", "Rate, 100"),
        ("raw_cv", "Counts, tuned"),
        ("rate_cv", "Rate, tuned"),
        ("raw1_laplace", "Counts, 1, Laplace"),
        ("rate1_laplace", "Rate, 1, Laplace"),
        ("rate_cv_laplace", "Rate, tuned, Laplace"),
    ]:
        key = method + "_index"
        v = updated.loc[(key, 3), :]
        counts.append(
            [
                label,
                *[f"{updated.at[(key, h), 'macro']:.3f}" for h in (1, 2, 3)],
                f"{v.wis:,.1f}",
                f"{v.coverage:.1%}",
            ]
        )
    centering = []
    for h in (1, 2, 3):
        for key, label in [
            ("scaled_index", "Original"),
            ("centered_index", "Centered"),
        ]:
            v = updated.loc[(key, h), :]
            centering.append(
                [
                    label,
                    str(h),
                    f"{v.mae_median:,.1f}",
                    f"{v.wis:,.1f}",
                    f"{v.wis_log:.3f}",
                    f"{v.coverage:.1%}",
                ]
            )
    h_dist = (
        pd.read_csv(NEW / "holdout_2026_dist_summary.csv")
        .query("window=='jan26_nov26'")
        .set_index(["model", "h"])
    )
    holdout_rows = []
    for h in (1, 2, 3):
        for key, label in [
            ("centered_history", "Ridge history"),
            ("centered_index", "Ridge + climate"),
            ("nb_rate1_history", "NB2 rate, 1"),
            ("nb_rate_cv_history", "NB2 rate, tuned"),
            ("nb_rate_cv_index", "NB2 rate + climate"),
        ]:
            v = h_dist.loc[(key, h), :]
            holdout_rows.append(
                [
                    label,
                    str(h),
                    f"{v.macro:.3f}",
                    f"{v.bias:+.1f}%",
                    f"{v.wis:,.1f}",
                    f"{v.coverage:.1%}",
                ]
            )
    refs = (HERE / "references.txt").read_text(encoding="utf8").strip().splitlines()
    return {
        "leads": main,
        "counts": table(
            ["History, precision", "1 mo", "2 mo", "3 mo", "WIS", "Cover"], counts
        ),
        "centering": table(
            ["Scaled errors", "Lead", "MAE", "WIS", "Log WIS", "Cover"], centering
        ),
        "features": features,
        "totals": table(["Model", "Total", "Error", "2024", "2025", "MAE"], totals),
        "distributions": table(
            ["Model", "Lead", "WIS", "Log WIS", "Cover", "Width"], prob
        ),
        "overlap": table(
            ["Archived model and weather", "1 month", "2 months", "3 months"], changes()
        ),
        "holdout": table(
            ["Model", "Lead", "Log RMSE", "Bias", "WIS", "Cover"], holdout_rows
        ),
        "refs1": "\n".join(refs[:12]),
        "refs2": "\n".join(refs[12:30]),
        "refs3": "\n".join(refs[30:]),
    }


def article() -> str:
    body = (HERE / "template.md").read_text(encoding="utf8")
    for key, text in content().items():
        assert body.count("{{" + key + "}}") == 1
        body = body.replace("{{" + key + "}}", text)
    return body


def workshop() -> str:
    raw = (HERE / "workshop.md").read_text(encoding="utf8")
    full = content()["leads"].splitlines()
    rows = [full[i] for i in (0, 1, 4, 5, 6, 7, 8)]
    rows[0] = rows[0].replace("Predictors", "Ridge model")
    return raw.replace("{{short_table}}", "\n".join(rows)).replace(
        "{{short_refs}}", short_refs()
    )


def check_update(body: str) -> None:
    q = pd.read_csv(NEW / "predictions.csv")
    s = pd.read_csv(NEW / "scores.csv").set_index(["model", "h"])
    for key, g in q.groupby(["model", "h"]):
        assert len(g) == 176
        v = s.loc[cast(tuple[str, int], key), :]
        assert np.isclose((g.actual - g.q50).abs().mean(), v.mae_median)
        assert np.isclose(g.actual.between(g.q10, g.q90).mean(), v.coverage)
        assert np.isclose(g.wis.mean(), v.wis)
        assert np.isclose(g.wis_log.mean(), v.wis_log)
        err = (np.log1p(g.actual) - np.log1p(g.point)) ** 2
        assert np.isclose(np.sqrt(err.groupby(g.division).mean()).mean(), v.macro)
    years = pd.read_csv(NEW / "year.csv").query(
        "h==1 and model in ['scaled_index','centered_index']"
    )
    assert len(years) == 4
    for _, obs in years.iterrows():
        assert f"{obs.wis:.1f}" in body and f"{obs.coverage:.1%}" in body
    tuned = read("paired").query("model=='cv_index' and base=='cv_history' and h==1")
    assert len(tuned) == 3
    for val in tuned[["delta", "lower", "upper"]].to_numpy(dtype=float).ravel():
        assert f"{val:.3f}".replace("-", "−") in body
    choices = pd.read_csv(NEW / "ridge_choices.csv").query("h==1")
    assert (choices.query("model=='cv_history'").choice == "main/1").sum() == 7
    assert (choices.query("model=='cv_index'").choice == "prior/1").sum() == 7
    assert (choices.query("model=='cv_index'").choice == "main/1").sum() == 2
    for model, h, month, cols in [
        ("scaled_index", 1, "2024-01", ["actual", "point", "q90"]),
        ("centered_index", 1, "2024-01", ["q90"]),
        ("scaled_index", 1, "2024-02", ["point", "q90"]),
        ("scaled_index", 1, "2024-10", ["q50"]),
        ("scaled_index", 1, "2025-08", ["actual", "point", "q50"]),
        ("scaled_index", 3, "2024-08", ["point", "q50"]),
        ("centered_index", 3, "2024-08", ["q95"]),
        *[
            (m, 3, "2024-08", ["point"])
            for m in ("raw1_index", "rate1_index", "rate_cv_index")
        ],
    ]:
        rec = q.loc[
            (q.model == model)
            & (q.division == "Dhaka")
            & (q.month == month)
            & (q.h == h)
        ].iloc[0]
        for col in cols:
            assert f"{rec[col]:,.0f}" in body
    for doc in (body, workshop()):
        for model, h, field, fmt in [
            ("scaled_index", 1, "wis", ".0f"),
            ("centered_index", 1, "wis", ".0f"),
            ("rate_cv_history", 3, "wis", ".0f"),
            ("rate_cv_index", 3, "wis", ".0f"),
            ("rate_cv_index", 3, "coverage", ".1%"),
            ("rate_cv_index", 3, "bias", ".0f"),
        ]:
            assert format(s.at[(model, h), field], fmt) in doc
        assert "{{" not in doc


def check_holdout(body: str) -> None:
    pt = pd.read_csv(NEW / "holdout_2026_summary.csv").set_index(
        ["window", "model", "h"]
    )
    dt = pd.read_csv(NEW / "holdout_2026_dist_summary.csv").set_index(
        ["window", "model", "h"]
    )
    assert float(str(pt.at[("jan26_nov26", "history", 1), "observed"])) == 181620
    assert float(str(pt.at[("sep26_nov26", "history", 1), "observed"])) == 145774
    for snippet in [
        "181,620",
        "145,774",
        f"{pt.at[('jan26_nov26', 'history', 1), 'macro']:.3f}",
        f"{pt.at[('jan26_nov26', 'index', 1), 'macro']:.3f}",
        f"{pt.at[('jan26_nov26', 'imputed', 1), 'macro']:.3f}",
        f"{pt.at[('jan26_nov26', 'cv_history', 3), 'bias']:+.1f}%".replace("-", "−"),
        f"{dt.at[('jan26_nov26', 'centered_history', 1), 'wis']:.1f}",
        f"{dt.at[('jan26_nov26', 'centered_history', 3), 'wis']:.1f}",
        f"{dt.at[('sep26_nov26', 'nb_rate_cv_history', 3), 'coverage']:.1%}",
    ]:
        if snippet not in body:
            raise ValueError(f"Missing 2026 holdout claim: {snippet}")


def validate(body: str) -> None:
    if body != article():
        raise ValueError("Manuscript differs from template or computed tables")
    check_update(body)
    check_holdout(body)
    text = body.split("## References")[0]
    check_references(body)
    check_references(workshop())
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
    (HERE / "AI4DPH.md").write_text(workshop(), encoding="utf8", newline="\n")
    (HERE / "manuscript.md").write_text(result, encoding="utf8", newline="\n")
    print(
        "Checked tables, point and interval scores, numerical claims and reference numbering."
    )
