"""Validate the two bibliographies and build a short citation list by stable identifier."""

import re

import pandas as pd
from previous import HERE

SHORT = [
    "10.1371/journal.pone.0353069",
    "10.1098/rsos.260746",
    "10.21203/rs.3.rs-9022720/v1",
    "10.1186/s12889-026-30602-7",
    "10.5281/zenodo.25581820",
    "10.17632/xmkrm5mpjt.1",
    "10.17632/z5mvwrfgsz.1",
    "fdab7e07f8d6",
    "10.1038/s41467-021-21496-7",
    "10.1371/journal.pcbi.1008618",
    "10.17632/cgwjshkx5k.2",
]


def short_refs() -> str:
    full = (HERE / "references.txt").read_text(encoding="utf8").splitlines()
    output = []
    for num, identifier in enumerate(SHORT, 1):
        unique = [l for l in full if identifier in l]
        if len(unique) != 1:
            raise ValueError(f"Check citation for {identifier}")
        line = unique[0].split(". ", 1)[1]
        if identifier.startswith("10."):
            author_source, details = line.split(". ", 1)
            journal = (
                details.replace("Tactical vs. strategic", "Tactical versus strategic")
                .split(". doi:")[0]
                .split(". ", 1)[-1]
            )
            if "Research Square" in line:
                journal = "Research Square. 2026. Preprint, v1"
            if identifier == "10.5281/zenodo.25581820":
                journal = "Zenodo. 2026. Dataset and code, v2.0.1"
            line = f"{author_source}. {journal}. doi:{identifier}."
        else:
            line = "prottoy94. Machine_Learning_Project. GitHub revision fdab7e07f8d6."
        output.append(f"{num}. {line}")
    return "\n".join(output)


def check_references(text: str) -> None:
    body, refs = text.split("## References", 1)
    ids = [int(m) for m in re.findall(r"^(\d+)\. ", refs, re.MULTILINE)]
    seen: dict[int, None] = {}
    for group in re.findall(r"\[([1-9][\d,–]*)\]", body):
        for item in group.split(","):
            start, *end = map(int, item.split("–"))
            stop = end[0] if end else start
            if start > stop or len(end) > 1:
                raise ValueError("Malformed citation range")
            for i in range(start, stop + 1):
                seen[i] = None
    dois = re.findall(r"doi:(10\.\d{4,9}/\S+?)\.(?=\s|$)", refs.lower())
    if (
        not ids
        or ids != list(range(1, len(ids) + 1))
        or list(seen) != ids
        or len(set(dois)) != len(dois)
    ):
        raise ValueError(
            "Check first appearance, unique identifiers and reference list"
        )


def changes() -> list[list[str]]:
    data = pd.read_csv(HERE / "evidence" / "matched_scores.csv")
    s = data.query("outcome=='archive'").set_index(["model", "stage", "climate", "h"])
    rows = []
    for model, label in [
        ("Ridge", "Ridge"),
        ("RandomForest", "Random forest"),
        ("XGBoost", "XGBoost"),
    ]:
        for stage, weather, source in [
            ("S10", "Mendeley", "panel"),
            ("S10", "ERA5", "ERA5"),
            ("S15", "area MERRA-2, lags 0-2", "MERRA-2"),
        ]:
            rows.append(
                [
                    f"{label}, {source}",
                    *[
                        f"{s.at[(model, stage, weather, h), 'delta']:+.3f}".replace(
                            "-", "−"
                        )
                        for h in (1, 2, 3)
                    ],
                ]
            )
    return rows
