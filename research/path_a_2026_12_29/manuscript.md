# Does weather improve forecasts of dengue admissions in Bangladesh? A comparison across three horizons

## Abstract

**Background.** The value of weather for hospital planning depends on how far ahead predictions are needed and which surveillance data are already available. We examined whether weather improved forecasts based on recent admission counts in Bangladesh and how that improvement varied with lead time.

**Methods.** We reconciled reported admissions in eight divisions from January 2022 through October 2025. For each of 22 target months starting January 2024, we fitted separate models for one, two and three months ahead using observations through the respective forecast origin. We compared log-scale ridge regressions and hierarchical negative binomial regressions (NB2), with and without climate suitability. We varied weather source, spatial aggregation, predictor lags and the availability of recent observations. We assessed errors by division and compared predictive quantiles using the weighted interval score (WIS).

**Results.** The evaluation covered 171,076 admissions in 176 division-months at each horizon. At one month, adding suitability, humidity and wind reduced mean division log root mean squared error from 0.672 to 0.638. With the same specification, error changed from 1.035 to 1.043 at two months and from 1.249 to 1.313 at three. Tuning on earlier forecasts improved the two-month comparison but failed to sustain a gain at three months. In NB2, weather reduced three-month WIS on the admissions scale from 1,175 to 1,105 while increasing log-scale WIS from 0.738 to 0.749. Its nominal 80% intervals covered 67.0% of three-month outcomes.

**Conclusions.** Recent admissions were a useful benchmark. Weather showed a small one-month advantage that depended on the comparator. At longer horizons, point and distributional scores sometimes favored different models. Forecasts require prospective evaluation with dated inputs before use for capacity planning.

**Keywords**  Bangladesh, dengue, surveillance, climate, probabilistic forecasting, hospital admissions

<!-- page -->

## Introduction

The 2023 dengue epidemic in Bangladesh placed substantial demands on hospitals beyond Dhaka [1,2]. An admission forecast can serve two different purposes. A hospital network preparing beds needs errors in numbers of patients. A national surveillance team comparing divisions may also want to detect large relative errors in places with fewer admissions. A forecast that works well for one purpose can perform poorly for the other.

Studies in Dhaka have linked dengue to lagged weather and to the interaction between mean temperature and daily temperature variation [3,4]. Other Bangladesh work has predicted annual incidence using seasonal climate [5]. A recent preprint compared weather models with and without lagged cases in Dhaka and Barishal [6]. At the national level, Haque and colleagues found that recent hospital admissions were informative for one-week forecasts [7]. Together these studies motivate a comparison against a strong history model at several monthly horizons.

Weather can carry information already reflected in recent admissions. An unusual epidemic year can also change both the fitted relationship and estimates of forecast uncertainty. In Singapore, more than two decades of weekly data supported joint evaluation of climate and serotype competition [8]. Clinical samples and surveillance reports document a shift toward DENV-2 in Bangladesh in 2023 [9,10]. Our short series contains only one such shared change under the reference chronology.

We therefore asked three questions. How much does weather add to admission history at one, two and three months? Can simpler weather features or different sampling locations explain the apparent improvement? Do forecasts that reduce typical point errors also give useful probability ranges for hospital admissions? We examined a 2023 year indicator separately to assess dependence on that particular epidemic.

## Methods

### Study unit and dates

The unit was a division-month of reported dengue hospital admissions. Hospital reporting location can differ from residence. We analyzed the eight divisions because published division totals could be reconciled across the two compilations, including dates with missing district details. District-level weather allowed a separate test of how the locations sampled affect predictions. All target periods had been examined previously. This is a retrospective analysis with no untouched test season.

<!-- page -->

### Reconstructing monthly admissions

The primary series used Saha and Sahajee Prachi’s extraction of Directorate General of Health Services (DGHS) reports [11], extending earlier work by Naher [12]. We included Dhaka city hospitals once. We differenced successive year-to-date totals within calendar years and used January totals directly. Retrospective corrections can therefore enter the month when the bulletin changed.

In July and August 2023, Rajshahi district sums exceeded the printed cumulative subtotals by nine admissions. We used the printed subtotals of 1,056 and 4,163. For 29–31 July 2024 only daily division counts were available. We added these to the cumulative figures through 28 July. Subtracting 1 August daily counts from that day’s totals provided a separate sensitivity check that uses information from the following month.

We compared the result with a public compilation [13] and examined the four largest daily disagreements against original reports. We checked the 46 national month-end figures against the DGHS bulletin archive. These checks can detect inconsistencies while leaving errors shared by both sources undetected.

### Weather sources and geographic coverage

The original weather series [13] sampled one point per division. A separate comparison with NASA POWER [14] matched 52,640 overlapping daily values across four variables at those points. We used monthly means of temperature, relative humidity and wind speed, and sums of daily rainfall in millimetres.

We also used the ERA5 series distributed with the admissions release [11,23,24]. The release contains Open-Meteo estimates at district headquarters. After removing the duplicate Dhaka City location, 64 districts occupied 59 distinct grid cells. We compared using the namesake district in each division with averaging all district locations equally each day. Two coordinates carried division-level match flags. Shared cells retained their district weights. Neither approach measures population-weighted exposure.

For comparability across products, these models used suitability and humidity. We omitted wind because ERA5 supplied daily maxima and the original series used means. A further ERA5 comparison added the monthly average daily temperature range, computed from district daily minima and maxima.

<!-- page -->

### Direct prediction and climate features

For target month t and lead h, the assumed forecast origin was the end of month t − h. At each origin we refitted a separate regression for that lead, using only training outcomes through the origin [17]. The earliest usable training targets were July, August and September 2022 at leads one, two and three. The common evaluation period was January 2024 to October 2025. Each forecast used observed past admissions. We never fed an intervening outcome into a longer-lead prediction.

Baselines carried forward either the latest observed count or the count twelve months before the target. The history regression included division indicators, sine and cosine pairs at the annual and semiannual frequencies, the latest log(1 + admissions) and the mean of the last six log counts. We fitted ridge regressions to log(1 + admissions), standardizing predictors within each training window. We left the intercept unpenalized. We fixed the penalty at 10 to reproduce the earlier one-month comparison. Penalization shrinks the fitted coefficients, so the relative performance of models with different numbers of variables can depend on this choice.

The conventional weather model added temperature, rainfall, humidity and wind plus squared temperature and humidity. The main specification used origin-month temperature, rainfall and humidity and the preceding month’s wind. This rule tests the latest available conditions at each lead. It imposes different target-relative lags as the lead increases.

The alternative model added humidity, wind and log(1 + K × H). Monthly habitat H = 30 + R exp(−R/300) for rainfall R peaks at 300 mm. The baseline and peak are fixed assumptions. The thermal function K follows trait models [15,16]. It combines squared biting rate, two transmission probabilities, survival through incubation, fecundity, egg-to-adult survival and development, divided by cubed adult mortality, under a square root. The inherited pathogen development coefficient is 0.0000665. The cited trait table gives 0.0000656 [16]. We retained the inherited value for comparability.

We compared K at the monthly mean with the average of K at daily mean temperatures. The difference measures aggregation over days. Neither version models hourly thermal fluctuations. Additional specifications substituted individual thermal or rainfall terms, log rainfall, raw weather or suitability at three successive months. This separates some consequences of transforming and combining weather variables.

<!-- page -->

### Model selection and information availability

In a separate sensitivity analysis, an inner rolling comparison at each origin selected the penalty from 1, 10 and 100 separately for each candidate family. Relative to the origin, the additional lags for temperature, rain, humidity and wind were (0, 0, 0, 1), (1, 2, 0, 1) or (1, 1, 1, 2). We included the original convention for continuity, a longer rainfall lag selected in a previous recursive analysis and a uniformly older specification. The middle choice recovers the earlier one-month lag pattern of (2, 3, 1, 2) relative to the target. History used only penalty selection. We minimized mean division log RMSE over the most recent 12 or fewer realized inner targets with at least six months of training outcomes per fit.

We distinguished three scenarios. First, we refitted models with weather one month older throughout. This changes the lag structure. Second, we kept the original fit and replaced only the unavailable current weather features at prediction time with their values twelve months earlier. Wind was already lagged. Third, we withheld the latest admissions, moving the training cutoff and both history features back one month while keeping the weather cutoff fixed. Actual release times and revisions were unavailable.

### Conditional count forecasts

We fitted a negative binomial regression (NB2) with the same seasonal and history variables, with and without suitability, humidity and wind. The log mean was the sum of an intercept, a division deviation, standardized predictors multiplied by their coefficients and an offset equal to the log of division population in millions. The October 2023 origin used the preliminary census [25]. From November 2023 we used the national report [26]. Population remained fixed within each fit. The offset represents size and cannot account for referral across divisions.

For mean μ and size k, variance was μ + μ²/k. We estimated the joint mode under independent zero-centered Gaussian priors. Standard deviations were 5 for the intercept, 1 for standardized slopes, 1 for division deviations and 2 for log k. This hierarchy partially pools divisions with a fixed prior scale. We re-estimated dispersion at every origin. Quantiles used the fitted count distribution conditional on the estimated parameters. They omit parameter uncertainty and assume conditional independence.

<!-- page -->

### From point predictions to distributions

We inverted fitted log values with exp(z) − 1 after bounding z to [0, 20]. This yields a geometric prediction on the shifted scale. It need not equal a conditional mean or median. For a mean sensitivity we multiplied exp(z) by the training average of exp(residual) and subtracted one [27]. We separately used recent realized forecast errors for the factor. A calculation using all evaluation outcomes served only to diagnose the magnitude of retransformation.

For ridge forecasts we used signed log errors from the latest 12 or fewer realized forecasts beginning July 2023. The first forecasts used six, five or four errors per division at the respective leads. To stabilize division scales, we added six times the pooled mean squared error to each division’s sum of squared errors, divided by its sample size plus six and took the square root. We pooled errors divided by these scales, then multiplied by the target division’s scale and added them to the projected log count. We truncated negative counts at zero. We also evaluated unscaled pooling and each division separately. These empirical intervals carry no guarantee of coverage. As a sensitivity analysis we removed all 2023 residuals and compared both approaches on a common later period beginning in October 2024.

We scored quantiles at 5%, 10%, 25%, 50%, 75%, 90% and 95% using twice the average quantile loss, equivalent to WIS for these levels [19,28]. We computed WIS on counts and after transforming both outcomes and quantiles with log(1 + count). We report central 80% coverage and width. We used randomized probability integral transforms (PIT) for discrete count forecasts [29] and randomized observation ranks for empirical ensembles.

### Paired comparisons

We calculated the root mean squared error (RMSE) of log(1 + count) in each division and averaged the eight values. We also calculated mean absolute error (MAE) in admissions and percentage error in the total (predicted minus observed, divided by observed). For paired changes we resampled blocks of consecutive target months with all divisions and models together [18]. We drew blocks separately within 2024 and 2025 without wrapping, truncating to the original year lengths. We report central 95% ranges of 4,000 resamples with three-month blocks and examine lengths two and six. Edge months receive less weight. These ranges describe sensitivity to the sampled months.

<!-- page -->

### The 2023 indicator

We added a binary indicator for 2023 to the suitability regression as a diagnostic. This was the reference year of the reported shift from DENV-3 to DENV-2. The chronology is consistent with hospital data for 2024 [20] and reports of DENV-2 predominance in 2025 [10,21]. The national report and the local cohort have different sampling frames. The indicator simply marks a calendar year. It cannot distinguish a new predominant serotype from other events in 2023.

For comparison, an earlier analysis trained through December 2023 in seven divisions and predicted 2023 in the eighth. It used that division’s 2022 admission history, assigned the mean training division effect and fed predictions back into subsequent months. Concurrent outcomes from seven divisions made this a spatial comparison. We report the mean and sample standard deviation across eight dependent folds.

## Results

### Reported admissions

The panel contained 554,637 admissions over 46 months. Division sums matched national monthly increments in all 46 months. The comparison compilation differed in 29 months. Of 11,104 comparable daily division counts, 210 differed. The four largest discrepancies agreed with the newer extraction when checked against DGHS originals. Both July 2024 reconstructions gave 2,669 admissions. Three admissions shifted between Chattogram and Mymensingh with compensating differences in August.

The 22 target months included 89,604 admissions in Dhaka and 567 in Sylhet out of 171,076 nationally. The one-month suitability model had MAE of 1,128 in Dhaka and 14 in Sylhet. Log RMSE gave the reverse ordering, 0.407 and 0.994. Figure 1 shows how the scales differ across the eight divisions.

### Errors across horizons

At one month the history regression reduced log RMSE from 1.162 for persistence to 0.672. Adding conventional weather increased log RMSE to 0.688 but reduced MAE from 313 to 291 admissions. Suitability reduced both metrics, to 0.638 and 290. With the comparison compilation, history and suitability scored 0.690 and 0.655. With the alternative July boundary they scored 0.671 and 0.638.

<!-- page -->

### Where the forecasts missed

![One-month predictions and intervals by division](figures/trajectories.png)

**Figure 1. Monthly admissions and one-month predictions in eight divisions.** Each panel uses its own count scale. The shaded region is the central 80% interval for suitability with scaled residuals. The orange line adds the 2023 indicator to that model. Dotted vertical rules separate years. All weather models include recent admissions.

In October 2024, Dhaka hospitals reported 18,033 admissions against 14,788 predicted by the suitability regression. Across all divisions that month, the model predicted 25,056 against 30,879 reported. In August 2025 the error ran in the opposite direction, with 19,398 predicted against 10,496 reported.

<!-- page -->

### Lead time and data availability

**Table 1. Mean division log RMSE across 176 division-months per horizon**

| Predictors | 1 month | 2 months | 3 months |
| --- | ---: | ---: | ---: |
| Latest count | 1.162 | 2.108 | 2.856 |
| Same month last year | 1.550 | 1.550 | 1.550 |
| History | 0.672 | 1.035 | 1.249 |
| Conventional weather | 0.688 | 1.124 | 1.366 |
| Suitability | 0.638 | 1.043 | 1.313 |
| Tuned history | 0.681 | 1.065 | 1.252 |
| Tuned suitability | 0.635 | 0.985 | 1.352 |
| Older weather lags | 0.717 | 1.123 | 1.276 |
| Missing weather, seasonal substitute | 0.660 | 1.047 | 1.321 |
| History with later admission reports | 1.035 | 1.249 | 1.348 |
| Suitability with later admission reports | 1.054 | 1.288 | 1.392 |
| 2023 indicator with suitability | 0.733 | 1.162 | 1.396 |

*Lower values indicate smaller errors. Each column forecasts the same target months from a different origin. History includes season and division. All rows from conventional weather onward include admission history.*

At one month, suitability improved the monthly mean squared log error in 13 of 22 months. The change in mean division log RMSE was −0.0335, with a three-month block range of −0.0977 to +0.0005. Two-month blocks gave −0.093 to +0.015 and six-month blocks gave −0.076 to −0.025. The conclusion depends on the months represented in a short record.

With fixed lags, the change was +0.008 at two months (−0.056 to +0.085) and +0.064 at three (+0.013 to +0.144). After tuning both models on earlier targets, the corresponding changes were −0.080 (−0.288 to +0.068) and +0.100 (+0.009 to +0.181). At two months, the tuned suitability model selected the original lag pattern and a penalty of 100 in 17 of 22 forecasts. This suggests a role for regularization in the two-month result.

At one month, substituting the previous year’s weather at prediction time raised error from 0.638 to 0.660. Changing the weather lags throughout fitting and prediction raised it to 0.717. These experiments answer different questions. When the latest admissions were unavailable, the history model scored 1.035 and the suitability model scored 1.054. The latter still had access to the most recent weather.

<!-- page -->

### What the suitability index added

**Table 2. Alternative weather predictors and spatial aggregation**

| Predictors | 1 month | 2 months | 3 months |
| --- | ---: | ---: | ---: |
| Humidity and wind | 0.653 | 1.021 | 1.289 |
| Temperature | 0.665 | 1.078 | 1.329 |
| Thermal function | 0.662 | 1.017 | 1.242 |
| Rainfall | 0.657 | 1.021 | 1.281 |
| Rainfall response | 0.669 | 1.024 | 1.295 |
| Log rainfall | 0.674 | 1.027 | 1.305 |
| Monthly suitability | 0.638 | 1.043 | 1.313 |
| Daily thermal average | 0.645 | 1.057 | 1.317 |
| Three suitability lags | 0.678 | 1.049 | 1.248 |
| POWER, single point | 0.655 | 1.048 | 1.284 |
| ERA5, single location | 0.672 | 1.064 | 1.299 |
| ERA5, district average | 0.668 | 1.070 | 1.312 |
| ERA5, district average, daily thermal | 0.672 | 1.084 | 1.323 |
| ERA5, district average with DTR | 0.673 | 1.089 | 1.341 |

*All entries are mean division log RMSE. Rows 1–9 include history, humidity and wind. Rows 2–9 add the indicated weather features. The remaining rows use history, suitability and humidity without wind. DTR denotes daily temperature range.*

With fixed settings, the one-month gain over humidity and wind alone was 0.015. Comparable three-feature models using temperature, the thermal function or the rainfall response performed less well at this lead. The range for the difference between suitability and the thermal model included zero (−0.063 to +0.005). After tuning, the thermal model scored 0.637 versus 0.635 for suitability. Daily averaging of the thermal function did not improve the original monthly specification.

Under ERA5, averaging district locations instead of selecting a single location changed one-month error by −0.004 (range −0.008 to +0.004). With all district locations, adding the daily temperature range increased error slightly. The comparisons provide little evidence that the one-month advantage depends specifically on mosquito thermal biology.

<!-- page -->

### Comparing paired errors

![Differences between model errors across horizons](figures/paired.png)

**Figure 2. Changes in mean division log RMSE.** Points show the first model minus the second. Negative values favor the first. Lines show the central 95% of within-year block resamples. The ERA5 comparison keeps the product fixed. The NB2 comparison uses conditional means. The 2023 row is a calendar diagnostic. All comparisons include admission history.

### What a shared outbreak year can explain

The 2023 indicator increased one-month suitability error by 0.095 (range −0.030 to +0.215). In 2024 it increased error from 0.687 to 0.818 and changed underprediction from 14.9% to 26.9%. The first one-month forecast after the outbreak year contrasted 2023 against only six usable months of 2022. The indicator returned to zero in January, regardless of the actual timing of serotype replacement. Later fits added new observations outside 2023.

In the spatial analysis, adding the indicator to suitability without history reduced mean error by 0.420 (SD 0.513). After including admission history the change was +0.010 (SD 0.401). Four divisions improved and four worsened. In this setting the other divisions supplied contemporaneous information about the severity of 2023.

<!-- page -->

### Bias after transforming predictions back to counts

**Table 3. One-month point summaries and error in total admissions**

| Model | Total | Error | 2024 | 2025 | MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| History | 183,757 | +7.4% | -5.9% | +26.7% | 313 |
| Conventional weather | 175,466 | +2.6% | -11.7% | +23.3% | 291 |
| Suitability | 172,542 | +0.9% | -14.9% | +23.6% | 290 |
| Training smear | 237,194 | +38.6% | +19.2% | +66.9% | 431 |
| Past forecast smear | 237,164 | +38.6% | +13.6% | +74.9% | 606 |
| NB2 climate mean | 198,032 | +15.8% | -13.4% | +58.1% | 467 |
| NB2 climate median | 167,914 | -1.8% | -26.9% | +34.5% | 423 |

*The observed total was 171,076. Columns headed 2024 and 2025 show percentage errors for the year and January–October respectively. A positive error means overprediction. MAE is in admissions per division-month.*

The original inverse transformation produced an aggregate error of +0.9%. It underpredicted the larger 2024 total and overpredicted the smaller 2025 total. Retransformation with training residuals raised the pooled error to +38.6%. A correction estimated from earlier forecast errors also overpredicted substantially. Neither supplied a stable mean correction across seasons.

The mean signed log error, observed minus projected, was −0.0175. Averaging exp(error) over the entire evaluation gave 1.228. Applying this factor to the shifted predictions before subtracting one yielded 211,922 admissions. That calculation uses the outcomes it summarizes and is excluded from all model comparisons. The near-zero overall bias therefore offers little assurance of an accurate capacity estimate.

### Calibrating predictive distributions

For history, pooled log RMSE was 1.299 across 2023 calibration forecasts and 0.697 across evaluation forecasts. These pooled errors differ from the mean of division RMSEs in Table 1. Under the earlier expanding absolute-error method, suitability intervals covered 90.3% overall and all 22 Dhaka observations. In Dhaka, mean interval width was 9,531 admissions. Width accounted for 98.6% of the overall interval score.

With shorter, scaled residual histories, one-month coverage fell to 77.3% overall and 86.4% in Dhaka. Mean Dhaka width fell to 5,938. Estimating each division’s empirical quantiles separately gave 72.2% overall coverage. With four to twelve residuals, the lowest and highest observations often define the empirical interval. For example, with six independent continuous calibration errors and one new error, even the full observed range would cover only five of seven possible ranks.

<!-- page -->

### Accuracy and uncertainty at longer leads

**Table 4. Distributional scores for 176 outcomes at each horizon**

| Model | Lead | WIS | Log WIS | Cover | Width |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ridge history | 1 | 245.6 | 0.354 | 75.0% | 1,718 |
| Ridge + climate | 1 | 238.1 | 0.342 | 77.3% | 1,577 |
| NB2 history | 1 | 265.3 | 0.373 | 82.4% | 2,241 |
| NB2 + climate | 1 | 251.4 | 0.360 | 76.7% | 1,844 |
| Ridge history | 2 | 1,025.7 | 0.671 | 72.7% | 10,475 |
| Ridge + climate | 2 | 1,434.8 | 0.689 | 72.2% | 15,928 |
| NB2 history | 2 | 646.9 | 0.622 | 73.9% | 4,888 |
| NB2 + climate | 2 | 597.5 | 0.611 | 69.3% | 3,911 |
| Ridge history | 3 | 4,594.9 | 1.091 | 66.5% | 51,500 |
| Ridge + climate | 3 | 6,321.1 | 1.120 | 69.3% | 90,901 |
| NB2 history | 3 | 1,175.4 | 0.738 | 67.6% | 7,164 |
| NB2 + climate | 3 | 1,104.6 | 0.749 | 67.0% | 6,582 |

*Within each pair, + climate adds suitability, humidity and wind. WIS and mean 80% width use admission counts. Log WIS uses log(1 + admissions). Lower scores are better. Cover is the percentage of observed counts inside the central 80% interval.*

At one month, adding climate reduced WIS by 7.6 admissions for scaled ridge forecasts (range −20.7 to +7.7) and 14.0 for NB2 (−36.3 to +5.2). At two months the changes were +409.2 and −49.4. By three months NB2 had lower count-scale WIS with climate but slightly higher log WIS. The sum of the three-month NB2 climate means exceeded the aggregate observed count by 241.8%. The WIS change was −70.7 (−214.6 to +8.0) on counts and +0.012 (−0.013 to +0.035) on the log scale.

Extreme empirical upper tails drove the long-lead ridge scores. The 95th percentile for Dhaka in August 2024 at three months was 3,433,457, against 3,467 reported. At a long lead, unusually large positive log errors in 2023 became multiplicative adjustments to already high forecasts. We retained these estimates in scoring. For October 2024 through October 2025 alone, excluding 2023 residuals reduced three-month suitability WIS from 1,579 to 794, while log WIS rose from 0.527 to 0.566. This later subset omits the August failure and cannot establish how a replacement rule would have performed then.

<!-- page -->

### Distributional diagnostics

![Rank and probability integral transform histograms](figures/calibration.png)

**Figure 3. Calibration of forecasts with suitability.** Each panel contains 176 outcomes divided into ten equal bins. The dashed line indicates 10% per bin under uniformity. The top row ranks observations among the scaled residual forecasts. The bottom row shows randomized PIT values under the fitted NB2 distributions.

At three months, 49 of 176 observations fell in the lowest rank decile of the scaled ridge forecast and six in the highest. The NB2 histogram placed 30 in each extreme decile. These patterns distinguish a tendency to project counts too high from a distribution with too little probability in both tails. The diagnostics share outcomes across leads and are descriptive.

## Discussion

The clearest finding was the usefulness of recent hospital admissions. The one-month suitability regression combined that history with a nonlinear transformation of temperature and rainfall, humidity and wind. The improvement was small relative to the uncertainty across months. It diminished when the comparator also contained humidity and wind. Similar performance after tuning the thermal model weakens a claim that the full index captured a unique biological process.

The answer also depended on what was scored. At two months, the count model gave lower WIS with climate while the fixed ridge distribution gave higher WIS. A method that reduces absolute error in a large division can still miss smaller outbreaks. Evaluation on both scales makes these competing objectives visible.

<!-- page -->

### Implications for surveillance

A delay in reporting can matter because of what it removes from the information available at a particular date. Older weather may influence admissions that have already been observed. Conditioning on those admissions changes the incremental predictive question. For instance, weather two months earlier could have affected admissions last month, leaving little additional information in the older weather once that count enters the model. The fitted lag contrast cannot identify a biological delay or the effect of a reporting policy.

The same 2023 indicator applies across all divisions. Each division contributes information about a common shock, but none supplies an independent transition. A calendar indicator cannot represent the timing of replacement or subsequent immunity. Dated serotype shares, sample denominators and sampling locations across multiple transitions would permit a more direct evaluation.

### Limitations and next evaluation

Twenty-two target months cover fewer than two complete annual cycles. The analysis reused previously examined dates and explored multiple models. The shortest inner comparisons relied on partly observed annual cycles. At leads two and three, even some calibration forecasts after June 2023 used fewer than twelve training months. The 2023 epidemic could influence residual scales well into 2024. The six-month contribution to scale estimation was a modeling choice. We show alternatives because the data cannot establish an optimal pooling strength. Resampling cannot create additional seasons or correct these limitations.

We used aggregate reports, a fixed population scale within each fit and point weather estimates. Neither product establishes exposure for a hospital catchment. The available files cannot reconstruct what forecasters saw at each release. A prospective comparison should follow the practice of shared dengue forecast evaluations [22]. It should archive input vintages and forecast timestamps, specify the target and loss in advance, and retain subsequent revisions.

## Conclusion

In these divisions, recent admissions were an informative baseline at short leads. A small one-month gain with suitability did not persist consistently across horizons, sources and scoring rules. Large long-lead errors and poor calibration limit use of these predictions for hospital planning.

<!-- page -->

## Data, code and declarations

The accompanying archive includes aggregate data, source checks, code, predictions, calibration diagnostics and instructions to reproduce the analysis. Inputs are identified in references [11–14,23–26]. The analysis used no individual patient records. The authors must confirm the institutional ethics determination, funding, competing interests, contributions and permissions for public release before submission.

The weather comparison uses modified Copernicus Climate Change Service information (2026), via Open-Meteo and locations from GeoNames. Neither the European Commission nor ECMWF is responsible for use of this information. OpenAI Codex assisted with analysis code, evidence checks and drafting. The authors retain responsibility for interpreting and approving the work.

## References

1. Hossain K, Chowdhury S, Shanta IS, et al. Spatio-temporal patterns of dengue in Bangladesh during 2019 to 2023: Implications for targeted control strategies. PLoS Negl Trop Dis. 2024. doi:10.1371/journal.pntd.0012503.
2. World Health Organization. Dengue - Bangladesh. Disease Outbreak News. 11 August 2023. DON481.
3. Karim MN, Munshi SU, Anwar N, Alam MS. Climatic factors influencing dengue cases in Dhaka city: a model for dengue prediction. Indian J Med Res. 2012. 136(1), 32–39. PMID 22885261.
4. Sharmin S, Glass K, Viennet E, Harley D. Interaction of mean temperature and daily fluctuation influences dengue incidence in Dhaka, Bangladesh. PLoS Negl Trop Dis. 2015. doi:10.1371/journal.pntd.0003901.
5. Hossain MP, Zhou W, Ren C, et al. Prediction of dengue annual incidence using seasonal climate variability in Bangladesh between 2000 and 2018. PLOS Glob Public Health. 2022. doi:10.1371/journal.pgph.0000047.
6. Khondaker F, Kamrujjaman M. Climate-driven dengue forecasting in Bangladesh: Division-specific feature-set design and lag structure. arXiv. 2026. Preprint. arXiv:2604.18642v1.
7. Haque MZ, Ahmed MR, Saha M, et al. Nationwide evaluation of district-informed bottom-up and direct national approaches for one-week-ahead forecasting of dengue hospital admissions in Bangladesh. BMC Public Health. 2026. doi:10.1186/s12889-026-30204-3.
8. Finch E, Chang C, Kucharski AJ, et al. Climate variation and serotype competition drive dengue outbreak dynamics in Singapore. Nat Commun. 2025. doi:10.1038/s41467-025-66411-6.
9. Hasan A, Zamil MF, Trina AT, et al. Resurgence of dengue virus serotype 2: Findings from the 2023 Bangladesh outbreak. Am J Trop Med Hyg. 2024. doi:10.4269/ajtmh.24-0229.
10. WHO South-East Asia Region. Epidemiological Bulletin 23. 18 November 2026. Figure 1, p. 1. Bangladesh serotype surveillance reported by IEDCR.

<!-- page -->

## References continued

11. Saha D, Sahajee Prachi P. Daily district-level dengue hospitalisations, deaths and ERA5 weather in Bangladesh, 2022–2026. Mendeley Data, V1. 2026. doi:10.17632/xmkrm5mpjt.1.
12. Naher N. An empirical study of dengue outbreaks in Bangladesh using visibility graph and feature-ranking analysis. Mendeley Data, V1. 2026. doi:10.17632/z5mvwrfgsz.1.
13. prottoy94. Machine_Learning_Project. GitHub. Revision fdab7e07f8d6. github.com/prottoy94/Machine_Learning_Project.
14. NASA POWER. Daily API documentation. power.larc.nasa.gov/docs/services/api/temporal/daily/.
15. Mordecai EA, Cohen JM, Evans MV, et al. Detecting the impact of temperature on transmission of Zika, dengue, and chikungunya using mechanistic models. PLoS Negl Trop Dis. 2017. doi:10.1371/journal.pntd.0005568. Correction. 2022. doi:10.1371/journal.pntd.0010514.
16. Caldwell JM, LaBeaud AD, Lambin EF, et al. Climate predicts geographic and temporal variation in mosquito-borne disease dynamics on two continents. Nat Commun. 2021. doi:10.1038/s41467-021-21496-7.
17. Hyndman RJ, Athanasopoulos G. Forecasting: Principles and Practice. 3rd ed. OTexts. 2021. Section 5.10, time series cross-validation. otexts.com/fpp3/tscv.html.
18. Künsch HR. The jackknife and the bootstrap for general stationary observations. Ann Stat. 1989. doi:10.1214/aos/1176347265.
19. Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. J Am Stat Assoc. 2007. doi:10.1198/016214506000001437.
20. Shahrin L, Sarmin M, Alam T, et al. Progression of dengue during an outbreak (2024) in Dhaka, Bangladesh: a hospital based longitudinal study. Lancet Reg Health Southeast Asia. 2026. doi:10.1016/j.lansea.2026.100809.
21. Biswas RSR, Moharar T, Karim MR, et al. Predominance of Den 2 and Den 3 serotypes during the 2025 dengue outbreak in Chattogram, Bangladesh: Implications for Public Health Preparedness. medRxiv. 2026. Preprint. doi:10.64898/2026.02.21.26346763.
22. Johansson MA, Apfeldorf KM, Dobson S, et al. An open challenge to advance probabilistic forecasting for dengue epidemics. Proc Natl Acad Sci USA. 2019. doi:10.1073/pnas.1909865116.
23. Hersbach H, Bell B, Berrisford P, et al. The ERA5 global reanalysis. Q J R Meteorol Soc. 2020. doi:10.1002/qj.3803.
24. Zippenfenig P. Open-Meteo.com Weather API. Zenodo. 2023. doi:10.5281/zenodo.7970649.
25. Bangladesh Bureau of Statistics. Population and Housing Census. 2022 Preliminary Report, Table 2.3, p. 6. July 2022.
26. Bangladesh Bureau of Statistics. Population and Housing Census. 2022 National Report, vol. I, Table 3.1.4, p. 43. November 2023.
27. Duan N. Smearing estimate: A nonparametric retransformation method. J Am Stat Assoc. 1983. doi:10.1080/01621459.1983.10478017.
28. Bracher J, Ray EL, Gneiting T, Reich NG. Evaluating epidemic forecasts in an interval format. PLoS Comput Biol. 2021. doi:10.1371/journal.pcbi.1008618.
29. Czado C, Gneiting T, Held L. Predictive model assessment for count data. Biometrics. 2009. doi:10.1111/j.1541-0420.2009.01191.x.
