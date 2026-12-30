"""Serotype exposure-memory prototype v0.5.

This is a computational epidemiology prototype. It models serotype-specific
population exposure memory at an abstract statistical level; it contains no
procedures for engineering or releasing mosquitoes.

The v0.5 model was REJECTED after held-out evaluation. It is retained for
reproducibility and to document the failed hypothesis.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

SEROTYPES = ("DENV1","DENV2","DENV3","DENV4")

def update_exposure_memory(
    memory: np.ndarray,
    serotype_share: np.ndarray,
    admitted_cases: float,
    decay: float = 0.90,
    case_scale: float = 10_000.0,
) -> np.ndarray:
    """Case-derived exposure-memory proxy used in the rejected v0.5 experiment."""
    m = np.asarray(memory, dtype=float)
    p = np.asarray(serotype_share, dtype=float)
    if m.shape != (4,) or p.shape != (4,):
        raise ValueError("memory and serotype_share must have length 4")
    return decay*m + p*(float(admitted_cases)/float(case_scale))

def homotypic_memory(memory: np.ndarray, current_share: np.ndarray) -> float:
    return float(np.dot(np.asarray(memory), np.asarray(current_share)))

def heterotypic_memory(memory: np.ndarray, current_share: np.ndarray) -> float:
    m = np.asarray(memory)
    p = np.asarray(current_share)
    return float(np.dot(p, m.sum() - m))

def bounded_homotypic_modifier(
    homotypic_memory_value: float,
    q: float,
) -> float:
    """Bounded sensitivity experiment: incidence multiplier >= 0.05."""
    return max(0.05, 1.0 - float(q)*float(homotypic_memory_value))

# Scientific status:
# The unbounded case-memory model looked strong on late-2023 validation but
# over-suppressed 2024-2025 by ~68%. A bounded version selected q=0.
# Therefore this module MUST NOT be used for intervention counterfactuals.
