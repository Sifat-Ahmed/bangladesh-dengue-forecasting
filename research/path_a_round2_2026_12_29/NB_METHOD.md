# Penalized NB2 regression and Laplace prediction

This comparator estimates a joint maximum a posteriori (MAP) fit with fixed
partial-pooling priors. Each call to `nb_modes.fit(x, y, future, population, precision)`
uses one training window. Its `Mode` contains eight conditional means `mu`,
one shared NB2 `size` and eight marginal covariance matrices for the forecast
log mean and log size. The preceding Path A comparator used precision 1 and
plug-in predictions. This version lets the caller vary slope regularization
and integrate over an approximation to parameter uncertainty.

## Inputs and priors

The caller aligns all arrays by division. The raw feature array `x` has shape
(months, 8, features), `y` contains nonnegative integer counts with shape
(months, 8), `future` has shape (8, features), and `population` contains eight
positive numbers of residents. The caller constructs the lags and chooses the
population vintage available at the forecast origin. In the matched rate
comparison each lag is \(\log(1+Y/(P/10^6))\). The six-month term averages
these transformed values. See `comparison2.inputs` for the separate lag-scale
sensitivities. Changing the lag scale leaves the response in counts.

Let \(z_{td}\) denote features centered and divided by their standard deviations
over all training rows (divisor \(n\)). A feature constant during training
contributes zero at training and forecast time. For division \(d\) in month \(t\),

\[
\eta_{td} = \log(P_d/10^6) + a + z_{td}^{\mathsf T}\beta + b_d,\qquad
\mu_{td} = \exp(\eta_{td}),\qquad k = \exp(s).
\]

Conditionally independent NB2 counts have mean \(\mu_{td}\) and variance
\(\mu_{td}+\mu_{td}^2/k\). Independent, mean-zero Gaussian priors have
standard deviations 5 for \(a\), \(1/\sqrt{\lambda}\) for each standardized
slope, 1 for each division deviation \(b_d\), and 2 for \(s\).
The caller supplies finite \(\lambda>0\) as `precision`. Division shrinkage
is fixed. The NB2 likelihood and the ridge log-error objective have different
scales, so equal penalty numbers need not imply equivalent shrinkage.

## Optimization and projection

L-BFGS-B minimizes the negative log likelihood plus half the prior-weighted
sum of squares. A ridge fit to \(\log(Y+0.5)-\log(P/10^6)\) initializes
the regression at \(s=0\). The optimizer uses analytic gradients. A reported
optimization failure, a mode at the numerical log-size bounds \([-10,12]\),
or failure of positive-definite Cholesky factorization interrupts the fit.
Convergence to a global optimum is not guaranteed.

Let \(X\) include the intercept, standardized features and division indicators.
The observed Hessian \(H\) of the penalized loss is evaluated at the joint mode
in coordinates \((a,\beta,b,s)\). For a single row, set
\(p=k/(k+\mu)\), \(q=1-p\), \(c=q(kq-yp)\) and
\(d=\psi(k)-\psi(k+y)-\log p\), where \(\psi\) is the digamma function.
The likelihood contributions to the regression block, cross block and
log-size entry are respectively

\[
 X_i^{\mathsf T}(k+y)pq X_i,\qquad X_i^{\mathsf T}c,\qquad
 k(d-q)+k^2[\psi'(k)-\psi'(k+y)]-c.
\]

Sum over rows and add the prior precisions to the diagonal. For each forecast
row let \(A_d\) select the future linear predictor and log size. With
\(H=LL^{\mathsf T}\), solve \(B=L^{-1}A_d^{\mathsf T}\) and use
\(V_d=B^{\mathsf T}B=A_dH^{-1}A_d^{\mathsf T}\). This projection retains
covariance among slopes, intercepts and dispersion. The fixed offset changes
the location of \(\eta\) only.

## Predictions and diagnostics

`laplace(mode, actual, levels, uniform)` returns eight integrated means, an
8 by number-of-levels array of integer-valued quantiles, and eight randomized
PIT values. The approximation for each division is

\[
(\eta,s)\sim N_2\big((\log\widehat\mu_d,\log\widehat k),V_d\big),\qquad
E[Y_d]=\widehat\mu_d\exp(V_{d,11}/2).
\]

The mean is analytic. The predictive CDF at integer \(j\ge0\) is
\(E[I_p(k,j+1)]\), using the regularized incomplete beta function with
\(k=\exp(s)\) and \(\mu=\exp(\eta)\). A deterministic product Gauss–Hermite
rule uses 24 and 12 standard-normal nodes along the principal axes, with more
nodes along the larger variance. Raw product weights at most \(10^{-15}\)
are discarded before normalization. For level \(r\) the quantile is the
smallest integer \(j\) with \(F(j)\ge r\), found by bisection. Markov's
inequality supplies the upper bracket \(\lceil E[Y_d]/(1-r)\rceil\).
Only the PIT calculation uses the observed outcome and supplied uniform
variate \(u\), via \(F(y-1)+u[F(y)-F(y-1)]\) with \(F(-1)=0\).

This local Gaussian approximation can miss posterior skewness. Log-scale
uncertainty raises the integrated mean relative to the plug-in mean and can
amplify extrapolation. Forecasts remain conditional on the selected model,
penalty, population, observed lags and weather inputs. The model omits
residual spatial and temporal dependence, reporting uncertainty and model
selection uncertainty. The output consists of division-specific marginal
distributions. Their quantiles cannot be added to obtain national intervals.

## Numerical checks

From the project root, run
`python -m pytest -q research/path_a_round2_2026_12_29/test_nb_modes.py`.
Tests include agreement with a frozen unit-precision fit, finite differences
for all Hessian blocks, the zero-covariance limit, and an independent 56 by 56
Cholesky-based quadrature using SciPy NB2 CDFs and probability masses.

A separate convergence check covered both rate-history and rate-suitability
designs at all 22 targets and three horizons for precisions 1, 10 and 100.
For each of these 396 fits, the 64 by 28 rule evaluated the CDF at each
returned quantile and at the preceding integer. All 22,176 quantiles
satisfied \(F(j-1)<r\le F(j)\) under the denser rule. The largest absolute
PIT difference was \(1.90\times10^{-10}\) after rounding. This measures
quadrature stability for these fits. It does not establish posterior accuracy
or forecast calibration.
