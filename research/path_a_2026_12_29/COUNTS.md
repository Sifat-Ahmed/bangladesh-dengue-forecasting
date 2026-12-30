# Hierarchical negative binomial comparator

The comparator forecasts monthly hospital admissions for eight divisions. Each
call to `counts.forecast(x, y, future, population)` fits one forecast origin from
scratch. The caller supplies all arrays in the same division order.

| Input | Shape | Contents |
| --- | --- | --- |
| `x` | (months, 8, features) | Raw training predictors, without a constant or division indicators |
| `y` | (months, 8) | Nonnegative integer admissions aligned with the training predictors |
| `future` | (8, features) | Predictors available at the forecast origin for the selected lead (one to three months) |
| `population` | (8,) | Positive 2022 population counts, in persons |

The return tuple contains eight conditional means, the fitted common NB2 size
\(k\), and the fixed prior standard deviation of the division intercepts.
The division scale stays at 1 throughout the analysis. Only the eight
individual deviations are estimated at this level of the hierarchy.

## Specification

For month \(t\) and division \(d\), the model uses

\[
\log \mu_{td}=\log(P_d/10^6)+a+z_{td}^{\mathsf T}\beta+b_d,\qquad
E(Y_{td}\mid a,\beta,b,k)=\mu_{td},\qquad
\operatorname{Var}(Y_{td}\mid a,\beta,b,k)=\mu_{td}+\mu_{td}^2/k.
\]

The offset fixes the population coefficient at one. Measuring population in
millions sets the intercept scale. For each predictor, \(z\) subtracts its
training mean and divides by its training standard deviation (divisor \(n\)),
pooling all training months and divisions. Predictors constant in training
contribute zero, including at forecast time. No future rows enter these
statistics or parameter estimation. The caller is responsible for respecting
information availability when constructing lags.

The independent Gaussian priors use the following fixed standard deviations.

| Quantity | Prior mean | Prior SD |
| --- | ---: | ---: |
| Intercept \(a\) | 0 | 5 |
| Standardized slope \(\beta_j\) | 0 | 1 |
| Division deviation \(b_d\) | 0 | 1 |
| Log size \(\log k\) | 0 | 2 |

The shared intercept and exchangeable division deviations allow partial
pooling. The broad intercept prior keeps the fit finite even with no observed
events. The log-size prior regularizes dispersion in small samples. Each fit
jointly optimizes the conditional NB2 likelihood and Gaussian log priors in
the coordinates above, including the eight division deviations and log size.
L-BFGS-B uses analytic gradients and numerical bounds of \([-10,12]\) for
log size. The starting values use log counts with 0.5 added and a ridge fit
after subtracting the offset. The likelihood uses the original integer counts.
The optimizer raises an error on a reported failure. It offers no guarantee of
a global optimum.

## Interpretation

For probability \(q\), evaluate `scipy.stats.nbinom.ppf(q, k, k / (k + mu))`
at each fitted mean. The fitted mean and median can differ substantially.
These plug-in quantiles describe count variation conditional on the fitted
modes and supplied predictors. They omit uncertainty about coefficients,
division effects, size, predictor values and reporting. The fit assumes
conditional independence across observations with one shared dispersion.
It does not estimate residual spatial or temporal dependence, integrate out
random effects, sample a posterior or guarantee interval calibration.

We use the [2022 census](inputs/population.md) available at the end of each origin month. The October 2023 origin uses preliminary counts. From November 2023 we use the national report. The offset stays fixed within each fit. Population is a proxy for exposure.
Hospital catchments, referral patterns and reporting coverage can differ from
resident populations, so these predictions cannot establish infection rates.

## Checks

Run `python -m pytest -q research/path_a_2026_12_29/test_counts.py` from the
project root with the project environment active. Tests compare the objective
with SciPy's NB2 probability mass function and check the analytic gradient,
partial pooling, offset behavior, dispersion recovery, training-only scaling
and input validation.
