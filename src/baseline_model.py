"""Minimal deterministic baseline for software validation.

This is deliberately NOT yet the fitted research model. It verifies state transitions,
mass balance and coupling before Bayesian inference and spatialization are added.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import exp
from typing import Dict

try:
    from .thermal import (
        biting_rate,
        dengue_extrinsic_incubation_rate,
        mosquito_to_human_probability,
        human_to_mosquito_probability,
    )
except ImportError:
    from thermal import (
        biting_rate,
        dengue_extrinsic_incubation_rate,
        mosquito_to_human_probability,
        human_to_mosquito_probability,
    )

@dataclass
class State:
    # Human: primary-infection SEIR skeleton for v0.1 smoke tests.
    SH: float
    EH: float
    IH: float
    RH: float
    # Adult female mosquito infection states.
    SV: float
    EV: float
    IV: float

def step(
    x: State,
    temperature_c: float,
    dt_days: float = 1.0,
    human_incubation_days: float = 5.9,
    human_infectious_days: float = 5.0,
    mosquito_daily_mortality: float = 0.10,
    adult_female_recruitment: float = 0.0,
) -> State:
    NH = max(x.SH + x.EH + x.IH + x.RH, 1.0)
    a = biting_rate(temperature_c)
    p_vh = mosquito_to_human_probability(temperature_c)
    p_hv = human_to_mosquito_probability(temperature_c)
    sigma_v = dengue_extrinsic_incubation_rate(temperature_c)

    lambda_h = a * p_vh * x.IV / NH
    lambda_v = a * p_hv * x.IH / NH

    new_h = min(x.SH, lambda_h * x.SH * dt_days)
    prog_h = min(x.EH, (1.0 / human_incubation_days) * x.EH * dt_days)
    rec_h = min(x.IH, (1.0 / human_infectious_days) * x.IH * dt_days)

    new_v = min(x.SV, lambda_v * x.SV * dt_days)
    prog_v = min(x.EV, sigma_v * x.EV * dt_days)

    surv = max(0.0, 1.0 - mosquito_daily_mortality * dt_days)

    return State(
        SH=x.SH - new_h,
        EH=x.EH + new_h - prog_h,
        IH=x.IH + prog_h - rec_h,
        RH=x.RH + rec_h,
        SV=(x.SV - new_v) * surv + adult_female_recruitment * dt_days,
        EV=(x.EV + new_v - prog_v) * surv,
        IV=(x.IV + prog_v) * surv,
    )

def suppression_viable_fraction(
    wild_males: float,
    intervention_males: float,
    competitiveness: float,
    viable_offspring_fraction: float,
) -> float:
    """Common phenotype-level suppression operator.

    Returns the relative viable-recruitment factor implied by competition between
    wild males and an intervention-male class.
    """
    denom = wild_males + competitiveness * intervention_males
    if denom <= 0:
        return 1.0
    return (
        wild_males
        + competitiveness * viable_offspring_fraction * intervention_males
    ) / denom
