"""Conditional-mode NB2 comparator for the eight-division panel."""

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import digamma, expit, gammaln

Array = NDArray[np.float64]
DIVISIONS = 8
DIVISION_SD = 1.0


def _objective(
    theta: Array, design: Array, y: Array, offset: Array, precision: Array
) -> tuple[float, Array]:
    """Penalized negative log likelihood and gradient in log-size coordinates."""
    log_size = theta[-1]
    size = np.exp(log_size)
    # The log odds of failure are log(mu / size). Work on the log scale
    # throughout optimization so a trial step cannot overflow exp(eta).
    log_odds = design @ theta[:-1] + offset - log_size
    log_p = -np.logaddexp(0.0, log_odds)
    log_q = -np.logaddexp(0.0, -log_odds)
    log_prob = (
        gammaln(y + size) - gammaln(size) - gammaln(y + 1) + size * log_p + y * log_q
    )
    loss = -log_prob.sum() + 0.5 * (precision @ theta**2)
    d_eta = size * expit(log_odds) - y * expit(-log_odds)
    d_size = digamma(size) - digamma(size + y) - log_p
    gradient = precision * theta
    gradient[:-1] += design.T @ d_eta
    gradient[-1] += (size * d_size - d_eta).sum()
    return float(loss), gradient


def forecast(
    x: Array, y: Array, future: Array, population: Array
) -> tuple[Array, float, float]:
    """Fit one origin and return conditional means, NB2 size and prior division SD."""
    if (
        x.ndim != 3
        or len(x) == 0
        or x.shape[1] != DIVISIONS
        or future.shape != x.shape[1:]
        or y.shape != x.shape[:2]
        or population.shape != (DIVISIONS,)
    ):
        raise ValueError("Expected aligned monthly data for eight divisions")
    if not all(np.isfinite(a).all() for a in (x, y, future, population)):
        raise ValueError("All observations and predictors must be finite")
    if (population <= 0).any() or (y < 0).any() or (y != np.floor(y)).any():
        raise ValueError("Expected positive populations and nonnegative integer counts")

    features = x.reshape(y.size, x.shape[-1])
    center = features.mean(axis=0)
    scale = features.std(axis=0)
    scale[np.ptp(features, axis=0) == 0] = np.inf
    groups = np.eye(DIVISIONS)
    design = np.column_stack(
        (np.ones(y.size), (features - center) / scale, np.tile(groups, (len(x), 1)))
    )
    next_design = np.column_stack(
        (np.ones(DIVISIONS), (future - center) / scale, groups)
    )
    log_pop = np.log(population / 1e6)
    offset = np.tile(log_pop, len(x))
    # Prior precisions for intercept, standardized slopes, division and log(size).
    precision = np.ones(design.shape[1] + 1)
    precision[0] = 1 / 5**2
    precision[-DIVISIONS - 1 : -1] = 1 / DIVISION_SD**2
    precision[-1] = 1 / 2**2

    counts = y.ravel()
    initial = np.zeros_like(precision)
    initial[:-1] = np.linalg.solve(
        design.T @ design + np.diag(precision[:-1]),
        design.T @ (np.log(counts + 0.5) - offset),
    )
    result = minimize(
        _objective,
        initial,
        args=(design, counts, offset, precision),
        jac=True,
        method="L-BFGS-B",
        bounds=[(None, None)] * design.shape[1] + [(-10.0, 12.0)],
        options={"maxiter": 500, "maxls": 70, "ftol": 1e-12, "gtol": 1e-7},
    )
    if not result.success:
        raise RuntimeError(f"NB2 optimization failed: {result.message}")
    with np.errstate(over="raise", invalid="raise", under="raise"):
        mu = np.exp(next_design @ result.x[:-1] + log_pop)
    return mu, float(np.exp(result.x[-1])), DIVISION_SD
