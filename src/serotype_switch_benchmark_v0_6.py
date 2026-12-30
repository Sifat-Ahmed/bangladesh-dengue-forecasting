"""Compatibility API for an uncertain dominant-serotype chronology.

2025 nationwide dominance is not measured. Supply a scenario explicitly.
"""

from __future__ import annotations


def dominant_serotype(year: int, *, assumed_2025: str | None = None) -> str:
    table = {
        2018: "DENV2",
        2019: "DENV3",
        2020: "DENV3",
        2021: "DENV3",
        2022: "DENV3",
        2023: "DENV2",
        2024: "DENV2",
        2026: "DENV3",
    }
    if year == 2025:
        if assumed_2025 not in ("DENV1", "DENV2", "DENV3", "DENV4"):
            raise ValueError(
                "2025 nationwide dominance is uncertain; supply assumed_2025"
            )
        return assumed_2025
    return table[year]


def serotype_switch(year: int, *, assumed_2025: str | None = None) -> int:
    return int(
        dominant_serotype(year, assumed_2025=assumed_2025)
        != dominant_serotype(year - 1, assumed_2025=assumed_2025)
    )
