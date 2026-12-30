"""Hospital-admission observation model.

DGHS admitted cases are modeled as a noisy observation of latent infections,
not as the infection process itself.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.special import gammaln

def logistic(x):
    x = np.asarray(x, dtype=float)
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40, 40)))

def expected_admissions(
    primary_infections,
    secondary_infections,
    p_admit_primary,
    p_admit_secondary,
    reporting_probability,
):
    z1 = np.asarray(primary_infections, dtype=float)
    z2 = np.asarray(secondary_infections, dtype=float)
    rho = np.asarray(reporting_probability, dtype=float)
    return rho * (
        float(p_admit_primary) * z1 +
        float(p_admit_secondary) * z2
    )

def negbin_logpmf(y, mean, dispersion):
    """NB2 parameterization: Var(Y)=mean + mean^2/dispersion."""
    y = np.asarray(y, dtype=float)
    mu = np.maximum(np.asarray(mean, dtype=float), 1e-12)
    k = max(float(dispersion), 1e-9)
    return (
        gammaln(y + k) - gammaln(k) - gammaln(y + 1.0)
        + k * np.log(k / (k + mu))
        + y * np.log(mu / (k + mu))
    )

def negbin_loglik(y, mean, dispersion):
    return float(np.sum(negbin_logpmf(y, mean, dispersion)))
