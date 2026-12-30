"""Penalized NB2 fits and marginal predictive distributions, see NB_METHOD.md."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import betainc, digamma, expit, gammaln, polygamma, roots_hermitenorm

Array = NDArray[np.float64]
DIVISIONS = 8


@dataclass(frozen=True)
class Mode:
    """Plug-in means and size, plus marginal 2x2 covariances of (log mean, log size)."""

    mu: Array
    size: float
    covariance: Array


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


def _hessian(
    theta: Array, design: Array, y: Array, offset: Array, precision: Array
) -> Array:
    """Observed negative log posterior curvature in the optimization coordinates."""
    k = np.exp(theta[-1])
    logits = design @ theta[:-1] + offset - theta[-1]
    p, q = expit(-logits), expit(logits)
    weight = (k + y) * p * q
    cross = q * (k * q - y * p)
    d_size = digamma(k) - digamma(k + y) + np.logaddexp(0.0, logits)
    h = np.diag(precision)
    h[:-1, :-1] += design.T @ (weight[:, None] * design)
    h[:-1, -1] = h[-1, :-1] = design.T @ cross
    h[-1, -1] += (
        k * (d_size - q) + k**2 * (polygamma(1, k) - polygamma(1, k + y)) - cross
    ).sum()
    return h


def fit(x: Array, y: Array, future: Array, population: Array, precision: float) -> Mode:
    """Fit one origin. Precision applies only to standardized slopes."""
    if not np.isfinite(precision) or precision <= 0:
        raise ValueError("Slope precision must be positive and finite")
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
    prior = np.ones(design.shape[1] + 1)
    prior[0] = 1 / 5**2
    prior[1 : -DIVISIONS - 1] = precision
    prior[-1] = 1 / 2**2

    counts = y.ravel()
    initial = np.zeros_like(prior)
    initial[:-1] = np.linalg.solve(
        design.T @ design + np.diag(prior[:-1]),
        design.T @ (np.log(counts + 0.5) - offset),
    )
    result = minimize(
        _objective,
        initial,
        args=(design, counts, offset, prior),
        jac=True,
        method="L-BFGS-B",
        bounds=[(None, None)] * design.shape[1] + [(-10.0, 12.0)],
        options={"maxiter": 500, "maxls": 70, "ftol": 1e-12, "gtol": 1e-7},
    )
    if not result.success:
        raise RuntimeError(f"NB2 optimization failed: {result.message}")
    with np.errstate(over="raise", invalid="raise", under="raise"):
        mu = np.exp(next_design @ result.x[:-1] + log_pop)
    if not -10 < result.x[-1] < 12:
        raise RuntimeError("Log size reached a numerical bound at the mode")

    # Solve with the full Cholesky factor before extracting each 2x2 marginal.
    h = _hessian(result.x, design, counts, offset, prior)
    projection = np.zeros((DIVISIONS + 1, len(prior)))
    projection[:-1, :-1] = next_design
    projection[-1, -1] = 1
    projected = np.linalg.solve(np.linalg.cholesky(h), projection.T)
    joint = projected.T @ projected
    pairs = np.column_stack([np.arange(DIVISIONS), np.full(DIVISIONS, DIVISIONS)])
    covariance = joint[pairs[:, :, None], pairs[:, None, :]]
    return Mode(mu, float(np.exp(result.x[-1])), covariance)


@lru_cache(maxsize=4)
def _quadrature(primary: int, secondary: int) -> tuple[Array, Array]:
    """Product rule for independent standard normals."""
    x, wx = roots_hermitenorm(primary)
    y, wy = roots_hermitenorm(secondary)
    z = np.stack([np.repeat(x, secondary), np.tile(y, primary)])
    weights = np.outer(wx, wy).ravel()
    keep = weights > 1e-15
    return z[:, keep], weights[keep] / weights[keep].sum()


def _components(mode: Mode, primary: int, secondary: int) -> tuple[Array, Array, Array]:
    """Transform standard normals to the Gaussian over each pair of log parameters."""
    z, weights = _quadrature(primary, secondary)
    eigenvalues, vectors = np.linalg.eigh(mode.covariance)
    # Put the denser rule on the principal axis. Zero variance gives a point mass.
    root = vectors[:, :, ::-1] * np.sqrt(eigenvalues[:, None, ::-1])
    delta = root @ z
    mu = mode.mu[:, None] * np.exp(delta[:, 0])
    size = mode.size * np.exp(delta[:, 1])
    return size, size / (size + mu), weights


def laplace(
    mode: Mode, actual: Array, levels: Array, uniform: Array
) -> tuple[Array, Array, Array]:
    """Integrate the mean and NB2 CDF. Only the PIT depends on actual and uniform."""
    if levels.ndim != 1 or not levels.size or not ((levels > 0) & (levels < 1)).all():
        raise ValueError("Expected a vector of quantile levels inside (0, 1)")
    if (
        actual.shape != (DIVISIONS,)
        or not np.isfinite(actual).all()
        or (actual < 0).any()
        or (actual != np.floor(actual)).any()
    ):
        raise ValueError("Expected eight nonnegative integer actual counts")
    if uniform.shape != (DIVISIONS,) or not ((uniform >= 0) & (uniform <= 1)).all():
        raise ValueError("Expected eight uniform variates in [0, 1]")
    mean = mode.mu * np.exp(mode.covariance[:, 0, 0] / 2)
    size, prob, weights = _components(mode, 24, 12)

    def cdf(k: Array) -> Array:
        # I_p(size,k+1) for k>=0. Clamp k before calling betainc at k=-1.
        b = np.maximum(k, 0)[:, :, None] + 1
        values = betainc(size[:, None, :], b, prob[:, None, :]) @ weights
        if not np.isfinite(values).all():
            raise ArithmeticError("Nonfinite predictive CDF")
        return np.where(k < 0, 0.0, values)

    # Discrete generalized inverse. Markov's inequality guarantees a finite upper bound.
    lo = np.full((DIVISIONS, len(levels)), -1.0)
    hi = np.ceil(mean[:, None] / (1 - levels))
    if not (hi < 2**53).all():
        raise OverflowError("Predictive quantile search exceeds exact integer range")
    while (hi - lo > 1).any():
        mid = np.floor(lo + (hi - lo) / 2)
        below = cdf(mid) < levels
        lo = np.where(below, mid, lo)
        hi = np.where(below, hi, mid)

    left, right = cdf(np.column_stack((actual - 1.0, actual))).T
    pit = left + uniform * (right - left)
    return mean, hi, pit
