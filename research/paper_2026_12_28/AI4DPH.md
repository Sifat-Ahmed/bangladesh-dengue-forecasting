# Do weather and serotype changes improve monthly predictions of dengue admissions in Bangladesh?

## Aims

We evaluated whether weather and a national indicator of serotype change improved predictions of hospital admissions beyond recent admissions across the eight divisions of Bangladesh. We also examined how reporting delays and differences between two compilations of surveillance records affected the results.

## Background

Haque and colleagues found that recent admissions were particularly informative for one-week-ahead dengue predictions in Bangladesh [1]. In Singapore, more than two decades of weekly observations allowed researchers to evaluate weather and repeated changes in the predominant serotype [2]. Bangladesh experienced a shift from DENV-3 to DENV-2 in 2023 [3]. We asked what a shorter record could establish about the value of adding these data to routine surveillance.

## Data and methods

We reconstructed monthly reported admissions from January 2022 through October 2025 using an extraction of Directorate General of Health Services (DGHS) bulletins [4,5]. We differenced successive cumulative totals within years and counted Dhaka city hospitals once. When district sums disagreed with the published Rajshahi subtotals for July and August 2023, we used the printed subtotals. We reconstructed July 2024 from the 28 July cumulative counts and the next three daily summaries. We compared the resulting series with a separate public compilation [6].

For each target month from January 2024 through October 2025 we fitted pooled ridge regressions using earlier months only. We modeled the natural logarithm of one plus admissions. The history model included division, two annual harmonics, the preceding log count and the mean of the previous six log counts. We standardized inputs on training data and fixed the ridge penalty at 10.

We added weather recorded at one point per division [6,7]. Temperature, monthly rainfall and humidity entered at one month’s lag and wind at two. The weather regression included squared temperature and humidity. A second specification combined temperature and rainfall in a nonlinear suitability index based on mosquito traits [8] and a rainfall response peaking at 300 mm per month. It retained humidity and wind. We shifted all weather inputs back one additional month to examine sensitivity to delayed availability.

We averaged division-specific root mean squared errors (RMSEs) on the log scale. For paired differences, we resampled three-month blocks of errors 4,000 times, preserving the eight divisions together. We treated the comparisons as retrospective because the evaluation years had been examined previously. We examined an annual serotype indicator separately because the timing of its availability was unclear.

<!-- page -->

## Results

The reconstruction matched national month-end increments in all 46 months. The separate compilation differed in 29. For each of the four largest daily discrepancies, the original report supported the newer extraction. These targeted checks cannot establish the overall accuracy of either source.

**Table 1. One-month-ahead errors across 176 division-months**

| Model | Mean log RMSE | MAE | Total bias |
| --- | ---: | ---: | ---: |
| Last month | 1.162 | 551 | −7.7% |
| Same month last year | 1.550 | 1,497 | +123.9% |
| History | 0.672 | 313 | +7.4% |
| History + weather | 0.688 | 291 | +2.6% |
| History + suitability | 0.638 | 290 | +0.9% |
| History + delayed suitability | 0.717 | 330 | +3.6% |

*MAE is mean absolute error in admissions. Positive bias indicates overprediction.*

Adding suitability changed log RMSE by −0.034. The central 95% of block resamples ranged from −0.089 to +0.021. The advantage disappeared with delayed weather. Despite its small overall bias, the suitability model underestimated 2024 admissions by 14.9% and overestimated January to October 2025 by 23.6%.

Coding a switch in 2023 alone increased log RMSE by 0.095 when added to history and suitability. Allowing either continuation or a new switch in 2025 did not improve the history-adjusted comparison that year. In a separate 2023 analysis using concurrent observations from seven divisions to predict the eighth, the switch reduced error with suitability alone. With history included, four divisions improved and four worsened.

## Interpretation

Recent admissions provided a useful benchmark. The small gain from climate suitability depended on weather timing. A national indicator identifying a single outbreak year cannot separate a serotype effect from other shared shocks. Prospective evaluation requires forecasts issued before outcomes are reported and serotype observations dated by their availability.

## References

1. Haque MZ, et al. Nationwide evaluation of district-informed bottom-up and direct national approaches for one-week-ahead forecasting of dengue hospital admissions in Bangladesh. BMC Public Health. 2026. doi:10.1186/s12889-026-30204-3.
2. Finch E, et al. Climate variation and serotype competition drive dengue outbreak dynamics in Singapore. Nat Commun. 2025. doi:10.1038/s41467-025-66411-6.
3. WHO South-East Asia Region. Epidemiological Bulletin 23. 18 November 2026. Figure 1, p. 1. Bangladesh serotype surveillance reported by IEDCR.
4. Saha D, Sahajee Prachi P. Daily district-level dengue hospitalisations, deaths and ERA5 weather in Bangladesh, 2022–2026. Mendeley Data, V1. 2026. doi:10.17632/xmkrm5mpjt.1.
5. Naher N. An empirical study of dengue outbreaks in Bangladesh using visibility graph and feature-ranking analysis. Mendeley Data, V1. 2026. doi:10.17632/z5mvwrfgsz.1.
6. prottoy94. Machine_Learning_Project. Admission and weather data. GitHub revision fdab7e07f8d6.
7. NASA POWER. Daily API documentation for meteorology and solar energy. power.larc.nasa.gov/docs/services/api/temporal/daily/.
8. Caldwell JM, et al. Climate predicts geographic and temporal variation in mosquito-borne disease dynamics on two continents. Nat Commun. 2021. doi:10.1038/s41467-021-21496-7.
