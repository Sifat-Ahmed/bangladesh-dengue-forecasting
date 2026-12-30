"""Keep the original historical methods and numerical inputs in one location."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "path_a_2026_12_29"
T = OLD / "tables"
sys.path.insert(0, str(OLD))
from build_revision import run as first_round
from calibration import Q, detail, offset_population, residual_dist, uniform, wis
from design import DIV, FROZEN, MONTHS, A, Panel, design, fixed, load, ridge
from evaluation import paired, score_contrast, summarize


def check_previous() -> None:
    m = json.loads((T / "manifest.json").read_text())
    for base, section in [(ROOT, "files"), (T, "tables")]:
        for name, digest in m[section].items():
            if hashlib.sha256((base / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Historical file changed: {name}")


__all__ = [
    "DIV",
    "FROZEN",
    "HERE",
    "MONTHS",
    "OLD",
    "ROOT",
    "A",
    "Panel",
    "Q",
    "T",
    "check_previous",
    "design",
    "detail",
    "first_round",
    "fixed",
    "load",
    "offset_population",
    "paired",
    "residual_dist",
    "ridge",
    "score_contrast",
    "summarize",
    "uniform",
    "wis",
]
