"""Numerical checks on joint NB2 modes and the integrated predictive distribution."""

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.stats import nbinom

A = NDArray[np.float64]
LEVELS = np.array([0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95])


def _panel() -> tuple[A, A, A, A]:
    rng = np.random.default_rng(917)
    x = rng.normal(size=(17, 8, 3))
    pop = np.arange(6.0, 22.0, 2.0) * 1e6
    mu = (pop / 1.0e6) * np.exp(1 + 0.9 * x[:-1, :, 0] - 0.35 * x[:-1, :, 1])
    y = rng.negative_binomial(1.7, 1.7 / (1.7 + mu)).astype(float)
    return x[:-1], y, x[-1], pop


def test_unit_precision_reproduces_legacy_forecast() -> None:
    from nb_modes import fit

    mode = fit(*_panel(), precision=1.0)
    # Frozen from path_a_2026_12_29/counts.forecast on _panel().
    expected = [
        40.51024403,
        12.90434474,
        106.51113092,
        3.24067592,
        114.29998967,
        50.31403138,
        128.14031934,
        184.93971336,
    ]
    np.testing.assert_allclose(mode.mu, expected, rtol=2e-6)
    assert mode.size == pytest.approx(1.69617865, rel=2e-6)
    assert mode.covariance.shape == (8, 2, 2)
    assert (np.linalg.eigvalsh(mode.covariance) > 0).all()


def test_slope_precision_shrinks_future_contrasts_and_constant_columns_drop() -> None:
    from nb_modes import fit

    x, y, future, pop = _panel()
    x[:, :, 2] = 4.0
    contrasts = []
    for precision in (0.7, 500.0):
        mode = fit(x, y, future, pop, precision)
        shifted = fit(x, y, future + [1.0, 0.0, 0.0], pop, precision)
        contrasts.append(np.log(shifted.mu / mode.mu))
        constant = fit(x, y, future + [0.0, 0.0, 1.0e5], pop, precision)
        np.testing.assert_array_equal(mode.mu, constant.mu)
        np.testing.assert_array_equal(mode.covariance, constant.covariance)
        assert mode.size == shifted.size
    assert (contrasts[0] > 2 * contrasts[1]).all()


@pytest.mark.parametrize("bad", [0.0, -1.0, np.nan, np.inf])
def test_invalid_prior(bad: float) -> None:
    from nb_modes import fit

    with pytest.raises(ValueError, match="precision"):
        fit(*_panel(), precision=bad)


def test_observed_hessian_including_log_size() -> None:
    from nb_modes import _hessian, _objective

    y = np.array([0.0, 3.0, 15.0, 375.0, 92.0])
    design = np.column_stack([np.ones(len(y)), np.linspace(-1.5, 2.0, len(y))])
    offsets = np.log([1.0, 8.0, 5.0, 9.0, 40.0])
    prior = np.array([0.04, 10.0, 0.25])
    theta = np.array([0.7, 1.1, -0.4])
    args = design, y, offsets, prior
    hessian = _hessian(theta, *args)
    for step, col in zip(1e-5 * np.eye(len(theta)), hessian.T, strict=True):
        left = _objective(theta - step, *args)[1]
        right = _objective(theta + step, *args)[1]
        np.testing.assert_allclose(col, (right - left) / 2e-5, rtol=1e-8, atol=1e-8)


def test_integrated_quantiles_bracket_higher_order_mixture_and_pit() -> None:
    from nb_modes import Mode, laplace

    mu = np.geomspace(0.2, 3000.0, 8)
    # Deliberately exercise both signs of dependence on dispersion.
    covariance = np.tile([[0.36, 0.14], [0.14, 0.16]], (8, 1, 1))
    covariance[::2, 0, 1] = covariance[::2, 1, 0] = -0.14
    mode = Mode(mu, 1.3, covariance)
    y = np.floor(mu)
    u = np.linspace(0.01, 0.99, 8)
    mean, q, pit = laplace(mode, y, LEVELS, u)
    np.testing.assert_allclose(mean, mu * np.exp(0.18))
    assert q.shape == (8, 7) and (q == np.floor(q)).all()
    z, w = np.polynomial.hermite.hermgauss(56)
    grid = np.array(np.meshgrid(z, z)).reshape(2, -1) * np.sqrt(2)
    weights = np.outer(w, w).ravel() / np.pi
    for i, matrix in enumerate(covariance):
        dm, dk = np.linalg.cholesky(matrix) @ grid
        size = mode.size * np.exp(dk)
        distribution = nbinom(size, size / (size + mu[i] * np.exp(dm)))
        ref = weights @ (distribution.cdf(y[i] - 1) + u[i] * distribution.pmf(y[i]))
        assert pit[i] == pytest.approx(ref, abs=2e-7)
        assert (distribution.cdf(q[i, :, None] - 1) @ weights < LEVELS).all()
        assert (distribution.cdf(q[i, :, None]) @ weights >= LEVELS).all()
    changed = laplace(mode, y + 400, LEVELS, 1 - u)
    np.testing.assert_array_equal(changed[0], mean)
    np.testing.assert_array_equal(changed[1], q)
    assert np.any(changed[2] != pit)


def test_zero_covariance_reduces_to_plugin() -> None:
    from nb_modes import Mode, laplace

    mu = np.geomspace(0.02, 46000.0, 8)
    mode = Mode(mu, 2.8, np.zeros((8, 2, 2)))
    y = np.floor(mu)
    u = np.linspace(0.03, 0.97, 8)
    mean, q, pit = laplace(mode, y, LEVELS, u)
    dist = nbinom(mode.size, mode.size / (mode.size + mu))
    np.testing.assert_array_equal(mean, mu)
    np.testing.assert_array_equal(q, dist.ppf(LEVELS[:, None]).T)
    np.testing.assert_allclose(pit, dist.cdf(y - 1) + u * dist.pmf(y), atol=1e-10)


def test_laplace_rejects_unaligned_or_invalid_diagnostics() -> None:
    from nb_modes import fit, laplace

    mode = fit(*_panel(), precision=10.0)
    y = np.ones(8)
    u = np.full(8, 0.42)
    for bad in (y + 0.1, -y, y[:1], y * np.inf):
        with pytest.raises(ValueError, match="actual"):
            laplace(mode, bad, LEVELS, u)
    for bad in (u[:, None], -u, 1 + u, u * np.nan):
        with pytest.raises(ValueError, match="uniform"):
            laplace(mode, y, LEVELS, bad)
    for bad in (LEVELS[:, None], LEVELS[:0], np.array([0.0, 1.0])):
        with pytest.raises(ValueError, match="levels"):
            laplace(mode, y, bad, u)
