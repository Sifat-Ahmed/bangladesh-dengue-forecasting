"""Checks for the conditional hierarchical count comparator."""

import counts
import numpy as np
import pytest
from scipy.stats import nbinom


def test_likelihood_and_gradient_match_nb2() -> None:
    y = np.array([0.0, 3.0, 29.0, 5000.0])
    design = np.array([[1.0, -1], [1.0, 0], [1.0, 1], [1.0, 2]])
    offset = np.log([1.0, 3.0, 5.0, 19.0])
    precision = np.array([0.04, 1.0, 0.25])
    theta = np.array([0.8, 1.2, -0.9])
    mu = np.exp(design @ theta[:-1] + offset)
    k = np.exp(theta[-1])
    value, gradient = counts._objective(theta, design, y, offset, precision)
    nll = -nbinom.logpmf(y, k, k / (k + mu)).sum()
    assert value == pytest.approx(nll + 0.5 * precision @ theta**2)
    for i, step in enumerate(1e-5 * np.eye(len(theta))):
        left = counts._objective(theta - step, design, y, offset, precision)[0]
        right = counts._objective(theta + step, design, y, offset, precision)[0]
        assert gradient[i] == pytest.approx((right - left) / 2e-5, rel=1e-5)


def test_population_offset_and_partial_pooling() -> None:
    x = np.zeros((2, 8, 1))
    y = np.tile([0.0, 0, 0, 0, 1, 1, 1, 1], (2, 1))
    population = np.full(8, 1e6)
    mu, _, sd = counts.forecast(x, y, x[0], population)
    assert sd == 1
    assert 0 < mu[0] < mu[-1] < 1
    # With no events, there is little information to move the division modes.
    population[-1] *= 2
    mu, _, _ = counts.forecast(x, y * 0, x[0], population)
    assert mu.shape == (8,)
    assert mu[-1] / mu[0] == pytest.approx(2, rel=0.025)


def test_refits_size_in_each_window() -> None:
    x = np.zeros((48, 8, 1))
    population = np.full(8, 1e6)
    for k in (0.5, 5.0):
        y = np.random.default_rng(41).negative_binomial(k, k / (k + 10), (48, 8))
        mu, size, _ = counts.forecast(x, y.astype(float), x[0], population)
        assert size == pytest.approx(k, rel=0.3)
        assert mu.mean() == pytest.approx(10, rel=0.25)


def test_scaling_uses_training_rows_only() -> None:
    x = np.ones((20, 8, 2))
    x[:, :, 0] = np.linspace(1.0, 2.0, 20)[:, None]
    y = np.rint(np.exp(2 * x[:, :, 0]))
    population = np.full(8, 1e6)
    mu, size, _ = counts.forecast(x, y, x[0], population)
    next_x = x[0].copy()
    next_x[0, 0] = 3.0
    next_x[:, 1] = 999.0
    other, refit_size, _ = counts.forecast(x, y, next_x, population)
    assert other[0] > mu[0]
    np.testing.assert_allclose(other[1:], mu[1:])
    assert size == refit_size
    scaled, _, _ = counts.forecast(200 * x - 1, y, 200 * next_x - 1, population)
    np.testing.assert_allclose(other, scaled, rtol=1e-4)


def test_rejects_invalid_input() -> None:
    x = np.zeros((2, 8, 1))
    y = np.ones((2, 8))
    pop = np.full(8, 1e6)
    for bad in (y * -1, y + 0.5, y * np.nan, y[:1]):
        with pytest.raises(ValueError):
            counts.forecast(x, bad, x[0], pop)
    with pytest.raises(ValueError):
        counts.forecast(x, y, x[0], pop * 0)
    with pytest.raises(ValueError):
        counts.forecast(x, y, x[0, :7], pop)
    with pytest.raises(ValueError):
        counts.forecast(x, y, x[0] + np.inf, pop)
