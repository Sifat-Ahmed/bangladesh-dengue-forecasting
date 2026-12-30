# Does weather improve forecasts of dengue admissions in Bangladesh? A comparison across three horizons

[Author 1]   ·   [Author 2]   ·   [Author 3]   ·   [Author 4]

## Abstract

**Background.** Bangladesh studies have reported mixed results when weather is used to forecast dengue. We asked how much weather adds to recent hospital admissions across eight divisions and whether the answer depends on forecast lead and the error measure.

**Methods.** We reconstructed monthly dengue admissions from January 2022 through October 2025. For each of 22 target months starting January 2024, we fitted separate models one, two and three months ahead using data through each forecast origin. We compared ridge regressions and penalized negative binomial regressions (NB2) fitted by maximum a posteriori estimation. We varied weather inputs, population scaling and regularization. We evaluated log-scale point errors and the weighted interval score (WIS), rescored previously released forecasts for the same months, and evaluated the frozen specifications out of sample on January–November 2026.

**Results.** The 2024–2025 window covered 171,076 admissions in 176 division-months per lead. Adding suitability, humidity and wind to a fixed ridge model reduced mean division log root mean squared error from 0.672 to 0.638 at one month, changed error from 1.035 to 1.043 at two months and from 1.249 to 1.313 at three. Tuning both models widened the one-month difference to −0.046, partly by worsening the history benchmark. Centering past errors reduced one-month suitability WIS from 238 to 192 admissions. In NB2 with per-capita history and tuned slope penalties, weather reduced three-month WIS from 982 to 676 admissions while predicted means exceeded observed totals by 120%. In archived one-month ridge forecasts, ERA5 weather reduced mean absolute error but increased log-scale error; two other weather sources reduced both errors, whereas all three increased mean absolute error for both tree models. In the 2026 out-of-sample holdout (181,620 admissions across 88 division-months), the one-month weather advantage reversed (0.653 for history versus 0.673 with suitability), rolling tuning underpredicted the surge by up to 65.1%, and centered ridge intervals outperformed NB2 on WIS at every lead once 2023 residuals left the calibration window.

**Conclusions.** Weather added modest, unstable predictive value at one month that reversed during the 2026 resurgence. Model rankings, tuning gains and interval calibration inverted between epidemic decline and resurgence, underscoring the need for prospective multi-season evaluation before operational hospital use.

**Keywords**  Bangladesh, dengue, hospital admissions, climate, forecasting

<!-- page -->

## Introduction

In 2023, Dhaka city accounted for 34% of reported dengue cases in Bangladesh [1]. By August, all 64 districts had reported cases [2]. A forecast for hospital planning needs to capture the number of patients in large divisions and the timing of increases in smaller ones. A national total can conceal large errors in opposite directions.

Weather may precede a rise in admissions. In Dhaka, Karim and colleagues used weather two months earlier to predict dengue [3]. Sharmin and colleagues found that the association with mean temperature varied with daily temperature fluctuations [4]. At the national level, seasonal climate has been used to predict annual incidence [5]. A suitable conditions index has also been evaluated against district data in Bangladesh and Sri Lanka [6]. Such associations can coexist with little forecast improvement if recent admissions already reflect earlier weather.

### What earlier forecasts tested

Liu and colleagues compared monthly forecasts across five divisions in 2022–2023 [7]. Al Mobin and Manara Begum used weather with daily series obtained by disaggregating counts [8]. Haque and colleagues found that recent admissions were prominent among predictors of national admissions one week ahead [9]. In a comparison covering January 2022 through October 2025, Khondaker and Kamrujjaman [10] tested four weather feature sets in Dhaka and Barishal, with and without the previous month’s cases. We use the same calendar period and ask how much weather adds once recent admissions are available.

Two Bangladesh studies address that question directly. In a national monthly analysis, Shafin [11] reported no statistically significant incremental contribution from lagged climate under rolling validation. That report is a preprint. At weekly resolution, Islam and colleagues [12] found that both an autoregressive model and seasonal ARIMA had smaller errors than a weather-informed model over a 32-week holdout. These results motivate an assessment at the division level, where outbreak sizes differ markedly.

<!-- page -->

### Forecast horizons, intervals and the comparison of interest

Fuad, Milki and Aziz [13] forecast monthly dengue counts one to six months ahead across 11 districts of Bangladesh. They compared aligned targets and removed groups of climate and serotype predictors in sensitivity analyses. The results depended on both model and objective. For instance, the best one-month outbreak alert and the best pooled longer-lead count prediction came from different models. Their temporal fusion transformer intervals missed the outbreak observations across leads.

Bangladesh researchers have also assessed probabilistic forecasts. Hossain and colleagues used the continuous ranked probability score and coverage to compare hybrid models in a preprint [14]. Rahman and Mohammed [15] released data, code and forecasts that include an eight-division analysis based on a panel compiled by Hasan and colleagues [16]. The release includes rolling one- to three-month predictions, ridge models, alternative weather products and interval scoring. Its division forecasts overlap our evaluation months. We therefore compare weather effects within each analysis and check sensitivity to the choice of outcome series.

In Mexico, adding climate to seasonal autoregression yielded inconsistent gains [17]. In Freetown, the effect of climate differed between count and renewal models [18]. Weekly data spanning repeated changes in circulating serotypes in Singapore supported joint evaluation of weather and serotype competition [19]. In Bangladesh, the 2023 shift toward DENV-2 [20,21] offers little replication within our short panel. We treat the outbreak year as a diagnostic.

Our main question is whether an apparent gain from weather survives changes in how a hospital forecast is evaluated. We hold the target months fixed across leads, vary when recent data are assumed to arrive, and compare errors in admissions with errors on a log scale. We also examine how carrying forecast errors forward from the 2023 outbreak affects interval calibration.

## Methods

### Study unit and dates

We analyzed monthly reported admissions in all eight divisions. Hospital location can differ from residence. Division totals allowed comparisons when district details were incomplete. The targets had been examined previously. All analyses are retrospective.

<!-- page -->

### Reconstructing monthly admissions

The primary series used Saha and Sahajee Prachi’s extraction of Directorate General of Health Services (DGHS) reports [22]. The compilers compared their series with Naher’s earlier dataset [23] and report copying no counts from it. We included Dhaka city hospitals once. We differenced successive year-to-date totals within calendar years and used January totals directly. Retrospective corrections can therefore enter the month when the bulletin changed.

In July and August 2023, Rajshahi district sums exceeded the printed cumulative subtotals by nine admissions. We used the printed subtotals of 1,056 and 4,163. For 29–31 July 2024 only daily division counts were available. We added these to the cumulative figures through 28 July. Subtracting 1 August daily counts from that day’s totals provided a separate sensitivity check that uses information from the following month.

We compared the result with a public compilation [24] and examined the four largest daily disagreements against original reports. We checked the 46 national month-end figures against the DGHS bulletin archive. These checks can detect inconsistencies while leaving errors shared by both sources undetected.

### Weather sources and geographic coverage

Daily weather from the compilation [24] matched independent NASA POWER queries at one point per division [25] across 52,640 overlapping values for four variables. We used monthly means of temperature, relative humidity and wind speed, and sums of daily rainfall in millimetres.

We also used the ERA5 series distributed with the admissions release [22,26,27]. The release contains Open-Meteo estimates at district headquarters. After removing the duplicate Dhaka City location, 64 districts occupied 59 distinct grid cells. We compared using the namesake district in each division with averaging all district locations equally each day. Two coordinates carried division-level match flags. Shared cells retained their district weights. For daily thermal suitability, we applied the nonlinear function to the daily division mean temperature, then averaged the resulting values over the month. Neither approach measures population-weighted exposure.

For comparability across products, these models used suitability and humidity. We omitted wind because ERA5 supplied daily maxima and the original series used means. A further ERA5 comparison added the mean of district daily temperature ranges. This additive term differs from the temperature interaction in the Dhaka study [4].

<!-- page -->

### Direct prediction and climate features

For target month t and lead h, the assumed forecast origin was the end of month t − h. At each origin we refitted a separate regression for that lead, using only training outcomes through the origin [28]. The earliest usable training targets were July, August and September 2022 at leads one, two and three. The common evaluation period was January 2024 to October 2025. Each forecast used observed past admissions. We never fed an intervening outcome into a longer-lead prediction.

Baselines carried forward either the latest observed count or the count twelve months before the target. The history regression included division indicators, sine and cosine pairs at the annual and semiannual frequencies, the latest log(1 + admissions) and the mean of the last six log counts. We fitted ridge regressions to log(1 + admissions), standardizing predictors within each training window. We left the intercept unpenalized. We fixed the penalty at 10 to reproduce the earlier one-month comparison. Penalization shrinks the fitted coefficients, so the relative performance of models with different numbers of variables can depend on this choice.

The conventional weather model added temperature, rainfall, humidity and wind plus squared temperature and humidity. The main specification used origin-month temperature, rainfall and humidity and the preceding month’s wind. This rule tests the latest available conditions at each lead. It imposes different target-relative lags as the lead increases.

The alternative model added humidity, wind and log(1 + K × H). Monthly habitat H = 30 + R exp(−R/300) for rainfall R peaks at 300 mm. The baseline and peak are fixed assumptions. The thermal function K follows trait models [29,30]. It combines squared biting rate, two transmission probabilities, survival through incubation, fecundity, egg-to-adult survival and development, divided by cubed adult mortality, under a square root. For mosquito development we used 0.0000786 as in the authors’ code [30], which clarifies an ambiguous exponent in Table 3 of that study. For comparability we kept the project’s pathogen development coefficient of 0.0000665. The published table and code use 0.0000656.

We compared K at the monthly mean with the average of K at daily mean temperatures. The difference measures aggregation over days. Neither version models hourly thermal fluctuations. Additional specifications substituted individual thermal or rainfall terms, log rainfall, raw weather or suitability at three successive months. This separates some consequences of transforming and combining weather variables.

<!-- page -->

### Model selection and information availability

In a separate sensitivity analysis, an inner rolling comparison at each origin selected the penalty from 1, 10 and 100 separately for each candidate family. Relative to the origin, the additional lags for temperature, rain, humidity and wind were (0, 0, 0, 1), (1, 2, 0, 1) or (1, 1, 1, 2). We included the original convention for continuity, a longer rainfall lag selected in a previous recursive analysis and a uniformly older specification. The middle choice recovers the earlier one-month lag pattern of (2, 3, 1, 2) relative to the target. History used only penalty selection. We minimized mean division log RMSE over the most recent 12 or fewer realized inner targets with at least six months of training outcomes per fit.

We simulated three delays. We refitted with weather one month older, substituted the previous year’s weather for unavailable origin-month observations at prediction only, or moved the admission cutoff and history features back one month while retaining current weather. Actual release times were unavailable.

### Penalized count forecasts

We fitted penalized negative binomial (NB2) models for counts Y with mean μ and variance μ + μ²/k. The log mean included the offset log M for division population M in millions, division deviations, season and history, with or without the main weather features. We used preliminary census figures [31] through October 2023 and the national report [32] thereafter, holding that vintage fixed within each fit.

The original history used log(1 + Y). We tested log(1 + Y/M) for the latest value and the six-month average of transformed values. A third specification used log((1 + Y)/M) to retain the original one-admission adjustment. The first per-capita transformation adds one admission per million, which has a larger effect on low counts.

At each origin we estimated the joint posterior mode under independent zero-mean Gaussian priors. Standard deviations were 5 for the intercept, 1 for division deviations and 2 for log k. Division pooling was fixed. For standardized slopes we compared prior precisions of 1, 10 and 100 and selected among them by the same rolling log RMSE criterion using conditional means. We used precision 1 for the shifted rate. Equal penalty values can imply different shrinkage under NB2 and ridge.

Plug-in quantiles condition on the mode. We also integrated the count distribution over a local Gaussian approximation [33]. We projected the inverse penalized Hessian onto log μ and log k for each division and used 24 by 12 Gauss–Hermite quadrature for the predictive distribution. This accounts approximately for parameter uncertainty given the selected model and inputs.

<!-- page -->

### From point predictions to distributions

We inverted fitted log values with exp(z) − 1 after bounding z to [0, 20]. This yields a geometric prediction on the shifted scale. It need not equal a conditional mean or median. For a mean sensitivity we multiplied exp(z) by the training average of exp(residual) and subtracted one [34]. We separately used recent realized forecast errors for the factor. A calculation using all evaluation outcomes served only to diagnose the magnitude of retransformation.

For ridge forecasts we used signed log errors from the latest 12 or fewer realized forecasts beginning July 2023. The first forecasts used six, five or four errors per division at the respective leads. To stabilize division scales, we added six times the pooled mean squared error to each division’s sum of squared errors, divided by its sample size plus six and took the square root. We pooled errors divided by these scales, then multiplied by the target division’s scale and added them to the projected log count. We truncated negative counts at zero. In a paired comparison, we subtracted the pooled median standardized error before rescaling. Using the lower empirical median makes the new predictive median equal to the point forecast by construction. We also evaluated unscaled pooling and each division separately. These empirical intervals carry no guarantee of coverage. As a sensitivity analysis we removed all 2023 residuals and compared both approaches on a common later period beginning in October 2024.

We scored quantiles at 5%, 10%, 25%, 50%, 75%, 90% and 95% using twice the average quantile loss, equivalent to WIS for these levels [35,36]. We computed WIS on counts and after transforming both outcomes and quantiles with log(1 + count). We report central 80% coverage and width. We used the randomized probability integral transform (PIT) for counts described in equations 1–2 of Czado and colleagues [37] and randomized observation ranks for empirical ensembles.

### Paired comparisons

We calculated the root mean squared error (RMSE) of log(1 + count) in each division and averaged the eight values. We also calculated mean absolute error (MAE) in admissions and percentage error in the total (predicted minus observed, divided by observed). We adapted the moving block bootstrap [38] by resampling consecutive months with all divisions and models together. We drew blocks separately within 2024 and 2025 without wrapping, truncating to the original year lengths. We report central 95% ranges of 4,000 resamples with three-month blocks and examine lengths two and six. Edge months receive less weight. These ranges describe sensitivity to the sampled months.



<!-- page -->

### The 2023 indicator

We used a binary indicator for the 2023 outbreak year. WHO had reported DENV-2 predominance by August 2023 [2]. Later reports described the change from DENV-3 [20,21]. DENV-2 predominated in a selected Dhaka cohort in 2024 [39]. In 2025 it represented 48.5% in national surveillance [21], while a Chattogram preprint described a higher local share [40]. A separate two-hospital preprint reported rising DENV-3 representation through 2025 [41]. These sources differ in sampling and publication date. The annual flag cannot isolate a serotype effect or provide an exposure available each month.

We also predicted 2023 for each division from its 2022 history and concurrent observations in the other seven. We assigned the mean training division effect and fed predictions forward. We report mean and sample standard deviation across eight dependent spatial folds.

### Comparison with archived forecasts

We rescored frozen forecasts from stages S10 and S15 of Rahman and Mohammed [15] for our 22 months. The 12,672 predictions came from ridge regression, random forest and XGBoost and included repeated reference fits. Within each stage, model and lead, we compared log RMSE and MAE with and without weather against both the original and our reconstructed counts.

### Out-of-sample evaluation in 2026

After freezing all model definitions, penalty grids, priors and calibration rules on the 2022–October 2025 panel, we evaluated the unchanged pipeline on November 2025 through November 2026 using the full Mendeley release [22] (complete division admissions through 3 December 2026 and ERA5 district weather through 1 December 2026) together with NASA POWER Daily API v2.10.6 queries at the same eight division coordinates. All 13 new month-end division sums matched national cumulative counts with zero discrepancy and zero negative increments, and October 2025 NASA POWER overlap matched the earlier archive to 0.000000 across all four variables. We report January–November 2026 (88 division-months; December 2026 was incomplete in the release) as the primary out-of-sample season, alongside November 2025–November 2026 (104 division-months) and the September–November 2026 surge (24 division-months). Division-level outcomes after October 2025 were never used during development, and September–November 2026 had never been scored at any level; however, national January–August 2026 totals appeared in earlier exploratory work and public 2026 year-to-date headlines were known, so we describe this as a frozen-model out-of-sample evaluation rather than a pre-registered blind forecast.

<!-- page -->

## Results

### Reported admissions

The panel contained 554,637 admissions over 46 months. Division sums matched national monthly increments in all 46 months. The comparison compilation differed in 29 months. Of 11,104 comparable daily division counts, 210 differed. The four largest discrepancies agreed with the newer extraction when checked against DGHS originals. Both July 2024 reconstructions gave 2,669 admissions. Three admissions shifted between Chattogram and Mymensingh with compensating differences in August.

The 22 target months included 89,604 admissions in Dhaka and 567 in Sylhet out of 171,076 nationally. The one-month suitability model had MAE of 1,128 in Dhaka and 14 in Sylhet. Log RMSE gave the reverse ordering, 0.407 and 0.994. Figure 1 shows how the scales differ across the eight divisions.

### Errors across horizons

At one month the history regression reduced log RMSE from 1.162 for persistence to 0.672. Adding conventional weather increased log RMSE to 0.688 but reduced MAE from 313 to 291 admissions. Suitability reduced both metrics, to 0.638 and 290. With the comparison compilation, history and suitability scored 0.690 and 0.655. With the alternative July boundary they scored 0.671 and 0.638.

<!-- page -->

### Where the forecasts missed

![One-month predictions and intervals by division](figures/trajectories.png)

**Figure 1. Monthly admissions and one-month predictions in eight divisions.** Each panel uses its own count scale. The shaded region is the central 80% interval for suitability with scaled residuals. The orange line adds the 2023 indicator to that model. Dotted vertical rules separate years. All weather models include recent admissions. The January 2024 spike reflects a calibration window containing only July–December 2023. Large positive log errors during the outbreak inflated the upper limit across divisions.

In January, Dhaka’s point forecast was 1,032 and the upper limit was 14,502 against 503 reported. In February the point forecast fell to 76 and the limit to 973.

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

At one month, suitability reduced mean squared log error in 13 of 22 months. The change in mean division log RMSE was −0.0335, with a three-month block range of −0.0977 to +0.0005. Two-month blocks gave −0.093 to +0.015 and six-month blocks gave −0.076 to −0.025. The conclusion depends on the months represented in a short record.

After tuning both models, the one-month difference was −0.046. The ranges for two-, three- and six-month blocks were −0.091 to −0.013, −0.088 to −0.022 and −0.071 to −0.042. History worsened from 0.672 to 0.681 and selected penalty 1 at seven origins. Suitability changed from 0.638 to 0.635. It selected penalty 1 with the earlier rainfall lag pattern at seven origins and with the main lags at two.

With fixed lags, the change was +0.008 at two months (−0.056 to +0.085) and +0.064 at three (+0.013 to +0.144). After tuning, the changes were −0.080 (−0.288 to +0.068) and +0.100 (+0.009 to +0.181). At two months, the tuned suitability model selected the original lag pattern and a penalty of 100 in 17 of 22 forecasts. This suggests a role for regularization in the two-month result.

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

**Figure 2. Changes in mean division log RMSE.** Points show the first model minus the second. Negative values favor the first. Lines show the central 95% of within-year block resamples. The ERA5 comparison keeps the product fixed. The NB2 comparison uses conditional means with count lags and slope precision 1. The 2023 row is a calendar diagnostic. All comparisons include admission history.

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

*NB2 uses count lags and precision 1. The observed total was 171,076. Columns headed 2024 and 2025 show percentage errors for the year and January–October respectively. A positive error means overprediction. MAE is in admissions per division-month.*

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

*Climate adds suitability, humidity and wind. Ridge uses uncentered scaled errors. NB2 uses count lags, precision 1 and plug-in quantiles. WIS and mean 80% width use admission counts. Log WIS uses log(1 + admissions). Lower scores are better. Cover is the percentage of observed counts inside the central 80% interval.*

At one month, adding climate reduced WIS by 7.6 admissions for scaled ridge forecasts (range −20.7 to +7.7) and 14.0 for NB2 (−36.3 to +5.2). At two months the changes were +409.2 and −49.4. By three months NB2 had lower count-scale WIS with climate but slightly higher log WIS. The sum of the three-month NB2 climate means exceeded the aggregate observed count by 241.8%. The WIS change was −70.7 (−214.6 to +8.0) on counts and +0.012 (−0.013 to +0.035) on the log scale.

Extreme empirical upper tails drove the long-lead ridge scores. The 95th percentile for Dhaka in August 2024 at three months was 3,433,457, against 3,467 reported. At a long lead, unusually large positive log errors in 2023 became multiplicative adjustments to already high forecasts. We retained these estimates in scoring. For October 2024 through October 2025 alone, excluding 2023 residuals reduced three-month suitability WIS from 1,579 to 794, while log WIS rose from 0.527 to 0.566. This later subset omits the August failure and cannot establish how a replacement rule would have performed then.

<!-- page -->

### Population scaling and regularization

**Table 5. NB2 forecasts with suitability under alternative histories and priors**

| History, precision | 1 mo | 2 mo | 3 mo | WIS | Cover |
| --- | ---: | ---: | ---: | ---: | ---: |
| Counts, 1 | 0.792 | 1.378 | 1.628 | 1,104.6 | 67.0% |
| Shifted rate, 1 | 0.793 | 1.380 | 1.632 | 1,100.0 | 67.6% |
| Rate, 1 | 0.859 | 1.349 | 1.620 | 1,029.7 | 65.3% |
| Rate, 10 | 0.877 | 1.324 | 1.495 | 796.4 | 68.8% |
| Rate, 100 | 0.967 | 1.386 | 1.694 | 410.4 | 93.8% |
| Counts, tuned | 0.784 | 1.482 | 1.851 | 829.4 | 72.2% |
| Rate, tuned | 0.886 | 1.421 | 1.772 | 676.0 | 71.6% |
| Counts, 1, Laplace | 0.797 | 1.398 | 1.649 | 1,116.9 | 69.3% |
| Rate, 1, Laplace | 0.863 | 1.372 | 1.650 | 1,039.4 | 65.9% |
| Rate, tuned, Laplace | 0.892 | 1.465 | 1.830 | 685.1 | 73.9% |

*The first three numeric columns report mean division log RMSE of predictive means. WIS and coverage of central 80% intervals refer to three months. Numbers beside the lag type are prior precisions. The shifted rate adds one admission before dividing by population. Tuned rows use rolling selection. Laplace rows integrate over parameter uncertainty.*

At precision 1, using per-capita history increased one-month error by 0.067 (range +0.011 to +0.122). The three-month change was −0.008 (−0.095 to +0.061). Retaining the one-admission adjustment while dividing by population left both errors close to those with count lags. This suggests that the treatment of low counts mattered for the one-month comparison.

At three months the rate model selected precisions of 1, 10 and 100 at 2, 11 and 9 origins. Tuning reduced aggregate overprediction from 223.0% to 119.7% and reduced WIS by 354 admissions, while log RMSE increased by 0.152. For Dhaka in August 2024, the original count model predicted 46,143, the rate model 36,414 and the tuned rate model 33,693. Even the lowest was almost ten times the 3,467 reported.

With tuned rate histories, adding weather lowered three-month log RMSE from 2.055 to 1.772 and WIS from 982 to 676 (change −306, range −571 to −72). Both models had higher log RMSE than fixed ridge with history alone (1.249). Selecting a single penalty after inspecting all target months would give a misleading account of achievable performance.

<!-- page -->

### When calibration moves the median

**Table 6. Effect of centering past log errors for ridge forecasts with suitability**

| Scaled errors | Lead | MAE | WIS | Log WIS | Cover |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 424.2 | 238.1 | 0.342 | 77.3% |
| Centered | 1 | 289.7 | 192.2 | 0.322 | 79.0% |
| Original | 2 | 996.0 | 1,434.8 | 0.689 | 72.2% |
| Centered | 2 | 615.4 | 934.3 | 0.545 | 84.1% |
| Original | 3 | 3,293.1 | 6,321.1 | 1.120 | 69.3% |
| Centered | 3 | 1,123.6 | 2,235.2 | 0.667 | 84.1% |

*Each pair uses identical point forecasts. MAE measures the mean absolute error of the predicted median in admissions. WIS is in admissions. Log WIS uses log(1 + admissions). Cover refers to the central 80% interval.*

At one month the point forecast had MAE of 289.7 admissions. Adding signed errors from earlier forecasts shifted the median and increased its MAE to 424.2, a 46.4% increase. In Dhaka in October 2024 the median fell from the point estimate of 14,788 to 12,411 against 18,033 reported. In August 2025 the median rose from 8,998 to 10,973 against 4,751 reported. In both cases the errors from earlier months moved the forecast further from the outcome.

Centering removed this shift by construction. At one month WIS fell by 45.8 admissions (range −106.7 to +0.2). The change varied by season. In 2024, WIS fell from 211.4 to 200.0 and coverage rose from 79.2% to 82.3%. In January–October 2025, WIS fell from 270.1 to 182.9 and coverage stayed at 75.0%.

With centered errors, adding weather to history changed WIS by −19.8 (−42.7 to −2.5) at one month and +613.1 (+91.5 to +1,519.0) at three. A change in calibration therefore affected the apparent value of weather.

Centering left the relative spread of log errors intact. In January 2024, all 48 calibration errors came from the latter half of 2023. In Dhaka the upper limit in Figure 1 fell only from 14,502 to 14,130. At three months in August 2024 the point prediction was 27,019 and the original median was 80,908. Centering lowered the 95th percentile to 1,146,640, still far above the observed count. These extreme values show the risk of reusing outbreak errors across seasons.

<!-- page -->

### Reassessment of an earlier eight-division forecast release

**Table 7. Change in mean division log RMSE after adding weather to archived forecasts**

| Archived model and weather | 1 month | 2 months | 3 months |
| --- | ---: | ---: | ---: |
| Ridge, panel | −0.061 | −0.063 | −0.010 |
| Ridge, ERA5 | +0.028 | +0.113 | +0.194 |
| Ridge, MERRA-2 | −0.022 | −0.004 | +0.012 |
| Random forest, panel | −0.006 | −0.060 | −0.040 |
| Random forest, ERA5 | −0.001 | +0.046 | +0.016 |
| Random forest, MERRA-2 | +0.006 | −0.038 | −0.034 |
| XGBoost, panel | −0.003 | +0.036 | +0.019 |
| XGBoost, ERA5 | +0.066 | +0.106 | +0.004 |
| XGBoost, MERRA-2 | +0.072 | −0.018 | +0.060 |

*Each entry compares a weather model with the matching history model. Negative values favor weather. We rescored predictions from Rahman and Mohammed [15] on the same 176 division-months per lead. Panel denotes temperature, humidity and pressure in the original dataset [16]. ERA5 uses division capitals and MERRA-2 uses area averages. For target month t at lead h, lag 0 is the forecast origin month T = t − h. Lags 1 and 2 refer to T − 1 and T − 2. We used archived counts. Supplementary scores include longer rain lags and both outcome series.*

Division counts differed in 47 of 176 records. The archived series totaled 171,119 admissions against 171,076 in our reconstruction. Absolute discrepancies summed to 2,929 admissions. The largest national differences were in October and November 2024, when the archived totals were 1,205 lower and 1,243 higher, respectively. These discrepancies alone cannot identify which records are correct.

At one month, adding ERA5 weather from division capitals to archived ridge forecasts raised mean division log RMSE by 0.028 while reducing count MAE by 122.4 admissions. Scoring against our reconstructed counts gave changes of +0.028 and −122.7. On the archived counts, panel weather reduced ridge log RMSE by 0.061 and MAE by 61.0 admissions. MERRA-2 reduced them by 0.022 and 102.6 admissions, respectively.

At the same lead, all three weather sources increased MAE for both tree models. With XGBoost, panel weather lowered log RMSE by 0.003, whereas ERA5 and MERRA-2 raised it by 0.066 and 0.072. The products differ in both source and spatial coverage.

The earlier models used different training periods, features and outcomes. Rescoring changes only the evaluation counts. The comparison tests whether the direction of a weather effect persists under another set of forecasts. The overlapping months provide no independent validation season.

<!-- page -->

### Distributional diagnostics

![Rank and probability integral transform histograms](figures/calibration.png)

**Figure 3. Calibration of forecasts with suitability.** Each panel groups 176 outcomes into ten equal bins. The dashed line marks the 10% expected under uniformity. The top rows show observation ranks within the original and centered ridge ensembles. The bottom rows show randomized PIT values for NB2 with count lags and precision 1, before and after integrating over parameter uncertainty.

At three months, the lowest and highest rank bins contained 49 and 6 outcomes with uncentered errors and 22 and 7 after centering. The corresponding NB2 bins contained 30 and 30 outcomes under plug-in prediction and 30 and 27 after integration. Mean NB2 interval width increased from 6,582 to 7,080 admissions, while coverage increased from 67.0% to 69.3%. For tuned rate lags, integration raised coverage from 71.6% to 73.9%. Parameter uncertainty alone did not explain the excess observations in the tails.

We display marginal distributions for each division. Sharing dates across leads and divisions reduces the independent information in the histograms. Adding the division quantiles would not give a calibrated national interval.

<!-- page -->

### Out-of-sample evaluation during the 2026 resurgence

**Table 8. Frozen-model out-of-sample evaluation in January–November 2026 (88 division-months, 181,620 admissions)**

| Model | Lead | Log RMSE | Bias | WIS | Cover |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ridge history | 1 | 0.653 | -14.6% | 297.8 | 81.8% |
| Ridge + climate | 1 | 0.673 | -24.7% | 312.4 | 72.7% |
| NB2 rate, 1 | 1 | 0.629 | +10.0% | 427.4 | 81.8% |
| NB2 rate, tuned | 1 | 0.613 | -19.5% | 430.7 | 83.0% |
| NB2 rate + climate | 1 | 0.681 | -23.5% | 457.1 | 79.5% |
| Ridge history | 2 | 0.834 | -27.4% | 411.1 | 76.1% |
| Ridge + climate | 2 | 0.891 | -31.4% | 410.8 | 76.1% |
| NB2 rate, 1 | 2 | 0.746 | +3.9% | 518.8 | 79.5% |
| NB2 rate, tuned | 2 | 0.810 | -33.4% | 567.1 | 70.5% |
| NB2 rate + climate | 2 | 0.846 | -25.7% | 583.6 | 78.4% |
| Ridge history | 3 | 0.894 | -34.6% | 480.2 | 71.6% |
| Ridge + climate | 3 | 0.927 | -33.0% | 464.8 | 69.3% |
| NB2 rate, 1 | 3 | 0.768 | +4.1% | 568.7 | 81.8% |
| NB2 rate, tuned | 3 | 0.883 | -40.8% | 690.9 | 69.3% |
| NB2 rate + climate | 3 | 0.853 | -31.1% | 633.3 | 71.6% |

*All specifications were frozen on the 2022–October 2025 analysis without retuning or redesign. Ridge rows use centered scaled residuals. NB2 rows use per-capita rate histories with fixed slope precision 1 or rolling precision selection. Lower Log RMSE and WIS are better. Cover is empirical coverage of nominal 80% intervals.*

Bangladesh experienced a major resurgence in 2026, with 181,620 reported admissions during January–November and 145,774 during the September–November surge alone (43,774 in September, 55,380 in October and 46,620 in November). Under the frozen models, the modest one-month weather advantage seen in 2024–2025 reversed completely. Fixed ridge history achieved mean division log RMSE of 0.653 (MAE 454.0, bias −14.6%), outperforming suitability (0.673, difference +0.020, three-month block range −0.026 to +0.060; MAE 551.2, bias −24.7%, winning 5 of 11 months) and conventional weather (0.679, +0.027).

<!-- page -->

Every weather ablation—humidity and wind (0.680), thermal kernel (0.681), rainfall response (0.679), daily thermal averaging (0.665), three-lag suitability (0.670) and all ERA5 specifications (0.658–0.672)—scored worse than history alone at one month. Substituting prior-year weather for current 2026 inputs scored 0.643, outperforming live 2026 suitability by −0.030. Suitability degraded one-month accuracy in the five highest-burden divisions (Dhaka +0.061, Chattogram +0.045, Barishal +0.077, Khulna +0.092, Mymensingh +0.043) and improved only in Rangpur (−0.111), Rajshahi (−0.037) and Sylhet (−0.007). Fixed history also led at two months (0.834 versus 0.891) and three months (0.894 versus 0.927), and across the full 13-month post-cutoff window from November 2025 through November 2026 (0.624, 0.800 and 0.848 versus 0.632, 0.841 and 0.877).

Rolling regularization tuning backfired across the regime shift. Having selected stronger penalties during the declining 2024–2025 seasons, tuned ridge history underpredicted 2026 by −19.4%, −51.8% and −65.1% across leads one to three (log RMSE 0.719, 0.974 and 1.087), and tuned suitability underpredicted by −29.8%, −41.0% and −54.1% (0.748, 0.882 and 1.063). Similarly, tuned NB2 rate history underpredicted three-month totals by −40.8% (WIS 690.9), whereas untuned NB2 rate history (precision 1) remained close to unbiased (+4.1%, log RMSE 0.768, WIS 568.7).

Once the 2023 epidemic left the 12-month calibration window, ridge upper tails stabilized (maximum 95th percentile 44,916 to 65,223 across all leads, versus >1 million in 2024), and centered ridge history beat tuned NB2 history on WIS at every lead: 297.8 versus 430.7 at one month, 411.1 versus 567.1 at two months and 480.2 versus 690.9 at three months (three-month paired difference −210.7, range −412.1 to −5.9, winning all 11 months). During the September–November 2026 surge, centered ridge history maintained 95.8%, 91.7% and 66.7% coverage across leads one to three, whereas tuned NB2 history fell to 70.8%, 45.8% and 37.5%.

<!-- page -->

### Division trajectories in the 2026 holdout

![One-month 2026 out-of-sample predictions and intervals by division](figures/holdout_2026.png)

**Figure 4. Frozen-model one-month forecasts in January–November 2026.** Each panel uses its own count scale. The shaded band shows the central 80% interval for centered ridge history after 2023 residuals exited the rolling calibration window. The dotted vertical line separates January–August from the previously unscored September–November surge. In the five highest-burden divisions, history tracks the autumn rise more closely than suitability, tuned suitability or tuned NB2.

<!-- page -->

## Discussion

Weather modestly improved the fixed one-month ridge forecast during 2024–2025, yet that advantage neither persisted across leads nor survived out of sample during the 2026 resurgence. Two internal checks had already qualified the 2024–2025 gain: humidity and wind alone accounted for much of it, a simpler thermal model performed similarly after tuning, and the wider tuned gap partly reflected deterioration in the history benchmark. The frozen-model 2026 holdout confirmed the fragility of that signal: fixed history outperformed every weather specification at all three horizons, and even prior-year seasonal weather outperformed live 2026 weather.

More broadly, contrasting 2024–2025 (post-2023 decline) against 2026 (major resurgence, coinciding with reported DENV-3 re-emergence [21]) demonstrates a phase-dependent inversion in both regularization and calibration. Rolling penalty selection learned heavy shrinkage during declining seasons and then severely underpredicted the next surge, while removing 2023 residuals from the rolling calibration window inverted the distributional ranking between centered ridge and NB2. Single-regime evaluations can therefore misidentify both the preferred model family and the optimal penalty strength.

### How the results compare with earlier work

A negative result for national totals and a small gain across divisions can coexist. Shafin [11] used national monthly data. Islam and colleagues [12] evaluated weekly outcomes. Our primary score gives each division equal weight and averages errors after a log transformation. A method can reduce absolute errors in high-volume divisions and still lose on that measure. The archived ridge forecasts of Rahman and Mohammed [15] showed this divergence under both sets of outcome counts. Neither comparison establishes that aggregation alone explains differences between studies.

Fuad and colleagues [13] found that the value of a predictor group varied by model. Removing serotype inputs improved their attention-based recurrent model. Their annual serotype shares and our year indicator encode different information. Their interval failure involved underprediction during outbreaks. Our ridge intervals could become extremely wide afterwards, when large past errors were applied to declining counts. Both findings caution against relying on pooled coverage alone.

In validation across 234 Brazilian municipalities, Roster and colleagues [42] found that a random forest using past cases alone gave the best overall one-month forecasts, although the best predictors varied by city. In Thailand, adding local weather reduced errors in 2024 and raised them in 2025 [43]. A comparison of two stations in one Thai province illustrates how location can influence estimates [44]. In our ERA5 comparison, averaging across district locations changed one-month error very little. That contrast holds the weather product fixed.

<!-- page -->

Evidence for longer leads depends on the comparator. A Colombian study found benefits at longer leads in some cities and months, with changes to both model and predictors [45]. In Vietnam, the operational D-MOSS system showed its largest gains over seasonal averages at four to six months [46]. These comparisons leave open how much weather alone adds to a model already using recent admissions.

### Implications for surveillance

Recent admissions were informative in a national weekly study [9]. They can also reflect earlier weather. If rain two months ago affected admissions last month, including those admissions can leave little additional predictive information in older rainfall. The effect of delaying an input therefore depends on which other observations are available. These scenarios cannot identify a biological delay or measure an actual reporting policy.

The same 2023 indicator applies across all divisions. It represents one common shock. Dated serotype shares, sample denominators and sampling locations across repeated transitions would allow a more direct test.

### Limitations and next evaluation

The 2024–2025 development window spanned 22 months and fewer than two complete annual cycles; adding the 11-month 2026 holdout extends coverage to a third epidemic season under frozen specifications, though national January–August 2026 totals and public year-to-date headlines were already known and December 2026 remained incomplete. We explored many specifications on 2024–2025 and added the count-model sensitivities, centering and archived comparison after examining initial results. At longer leads some early calibration forecasts used less than a year of training data. The 2023 outbreak affected interval widths well into 2024, whereas its departure reversed ridge and NB2 rankings in 2026. Our choice of six months of pooled information for residual scaling is uncertain. Block resampling cannot generate additional seasons.

We treated division counts as conditionally independent in NB2 and omitted uncertainty about selection and reporting. A fixed population and point estimates of weather need not represent hospital catchments. The files cannot reconstruct the inputs available at issue time. A prospective study could adopt shared targets and scoring rules from the retrospective dengue challenge [47] and archive dated forecasts and subsequent revisions as in multicountry real-time evaluations [48].

## Conclusion

Across 2024–2026, recent hospital admissions provided the most consistent benchmark. A modest one-month weather gain during 2024–2025 reversed during the 2026 resurgence, while rolling tuning and distributional rankings flipped between epidemic decline and resurgence. Operational hospital planning requires pre-registered prospective evaluation across multiple epidemic phases, with explicit choice between absolute patient counts and equal-weight division accuracy.

<!-- page -->

## Data, code and attribution

The analysis used aggregate reports, weather, census data and previously released forecasts [15,16,22,23,24,25,26,27,31,32]. No individual patient records were used. The accompanying code identifies source versions and describes how to reconstruct inputs, predictions, scores and figures. The primary extraction [22] is available under CC BY 4.0. We found no explicit redistribution licence for the separate compilation [24].

The archived forecasts were filtered by date and rescored under CC BY 4.0 [15,16]. The weather comparison used NASA Langley Research Center’s POWER project (including Daily API v2.10.6 for the October 2025–November 2026 extension, matching October 2025 overlap identically) and modified Copernicus Climate Change Service information (2026) via Open-Meteo, with locations from GeoNames. Neither the European Commission nor ECMWF is responsible for use of this information. OpenAI Codex assisted with analysis code, evidence checks and drafting. The authors retain responsibility for interpreting and approving the work.

## References

1. Hossain K, Chowdhury S, Shanta IS, et al. Spatio-temporal patterns of dengue in Bangladesh during 2019 to 2023: Implications for targeted control strategies. PLoS Negl Trop Dis. 2024. doi:10.1371/journal.pntd.0012503.
2. World Health Organization. Dengue - Bangladesh. Disease Outbreak News. 11 August 2023. DON481.
3. Karim MN, Munshi SU, Anwar N, Alam MS. Climatic factors influencing dengue cases in Dhaka city: a model for dengue prediction. Indian J Med Res. 2012. 136(1), 32–39. PMID 22885261.
4. Sharmin S, Glass K, Viennet E, Harley D. Interaction of mean temperature and daily fluctuation influences dengue incidence in Dhaka, Bangladesh. PLoS Negl Trop Dis. 2015. doi:10.1371/journal.pntd.0003901.
5. Hossain MP, Zhou W, Ren C, et al. Prediction of dengue annual incidence using seasonal climate variability in Bangladesh between 2000 and 2018. PLOS Glob Public Health. 2022. doi:10.1371/journal.pgph.0000047.
6. Islam J, Dowsett CK, Qi X, et al. Refining the suitable conditions index to predict dengue fever transmission in Bangladesh and Sri Lanka. Trop Med Health. 2026. 54:32. doi:10.1186/s41182-026-00908-8.
7. Liu B, Hossain MF, Hossain S. A comparative evaluation of multiple machine learning approaches for forecasting dengue outbreaks in Bangladesh. Sci Rep. 2025. 15:35931. doi:10.1038/s41598-025-19752-7.
8. Al Mobin M, Manara Begum A. Modelling climatic and temporal dynamics of dengue transmission in Bangladesh using deep learning models. PLOS Glob Public Health. 2026. 6:e0006405. doi:10.1371/journal.pgph.0006405.
9. Haque MZ, Ahmed MR, Saha M, et al. Nationwide evaluation of district-informed bottom-up and direct national approaches for one-week-ahead forecasting of dengue hospital admissions in Bangladesh. BMC Public Health. 2026. doi:10.1186/s12889-026-30204-3.
10. Khondaker F, Kamrujjaman M. Climate-driven dengue forecasting in Bangladesh: division-specific feature-set design and lag structure. R Soc Open Sci. 2026. 13:260746. doi:10.1098/rsos.260746.
11. Shafin MH. Do climate covariates improve national-scale dengue forecasting beyond autoregressive and seasonal structure? A 15-year time-series analysis from Bangladesh. Research Square. 2026. Preprint, v1. doi:10.21203/rs.3.rs-9022720/v1.
12. Islam R, Bhuiyan AH, Haque A, et al. Predicting dengue cases in Bangladesh using meteorological factors: a quasi-Poisson regression approach. BMC Public Health. 2026. doi:10.1186/s12889-026-30602-7.

<!-- page -->

## References continued

13. Fuad MM, Milki MS, Aziz RA. Tactical vs. strategic: An adaptable framework for horizon-dependent dengue forecasting using data-driven approaches with serotype and climate covariates in Bangladesh. PLoS One. 2026. 21:e0353069. doi:10.1371/journal.pone.0353069.
14. Hossain S, Safa MM, Juthi NF, Tasnia N. Bayesian hybrid statistical and machine learning models for dengue forecasting in Bangladesh: Temporal and spatial analysis for an early warning system. medRxiv. 2025. Preprint. doi:10.1101/2025.09.14.25335716.
15. Rahman MZ, Mohammed N. Monthly hospitalised dengue cases in Bangladesh (2017–2026) with division-level climate data, and code for leakage-free forecasting. Zenodo. 23 December 2026. Dataset and code, v2.0.1. doi:10.5281/zenodo.25581820.
16. Hasan M, Ifti EJ, Ifty F. Monthly Division-Level Dengue Cases & Mortality with Climate and Environmental Indicators in Bangladesh (2020–2025). Mendeley Data. 2025. V2. doi:10.17632/cgwjshkx5k.2.
17. Johansson MA, Reich NG, Hota A, Brownstein JS, Santillana M. Evaluating the performance of infectious disease forecasts: A comparison of climate-driven and seasonal dengue forecasts for Mexico. Sci Rep. 2016. 6:33707. doi:10.1038/srep33707.
18. Sesay MM, Ngunyi A, Imboga H. Probabilistic forecasting of monthly dengue cases using epidemiological and climate signals: A BiLSTM-Negative Binomial Model versus Mechanistic and Count-Model Baselines. PLOS Glob Public Health. 2026. 6:e0005404. doi:10.1371/journal.pgph.0005404.
19. Finch E, Chang CC, Kucharski A, Sim S, Ng LC, Lowe R. Climate variation and serotype competition drive dengue outbreak dynamics in Singapore. Nat Commun. 2025. doi:10.1038/s41467-025-66411-6.
20. Hasan A, Zamil MF, Trina AT, et al. Resurgence of dengue virus serotype 2: Findings from the 2023 Bangladesh outbreak. Am J Trop Med Hyg. 2024. doi:10.4269/ajtmh.24-0229.
21. WHO Regional Office for South-East Asia. Epidemiological Bulletin 23. 18 November 2026. Bangladesh, p. 1 and Figure 1. Historical GISAID and 2025 IEDCR data.
22. Saha D, Sahajee Prachi P. Daily district-level dengue hospitalisations, deaths and ERA5 weather in Bangladesh, 2022–2026. Mendeley Data, V1. 2026. doi:10.17632/xmkrm5mpjt.1.
23. Naher N. An empirical study of dengue outbreaks in Bangladesh using visibility graph and feature-ranking analysis. Mendeley Data, V1. 2026. doi:10.17632/z5mvwrfgsz.1.
24. prottoy94. Machine_Learning_Project. GitHub. Revision fdab7e07f8d6. github.com/prottoy94/Machine_Learning_Project.
25. NASA POWER. Daily API documentation. power.larc.nasa.gov/docs/services/api/temporal/daily/.
26. Hersbach H, Bell B, Berrisford P, et al. The ERA5 global reanalysis. Q J R Meteorol Soc. 2020. doi:10.1002/qj.3803.
27. Zippenfenig P. Open-Meteo.com Weather API. Zenodo. 2023. doi:10.5281/zenodo.7970649.
28. Hyndman RJ, Athanasopoulos G. Forecasting: Principles and Practice. 3rd ed. OTexts. 2021. Section 5.10, time series cross-validation. otexts.com/fpp3/tscv.html.
29. Mordecai EA, Cohen JM, Evans MV, et al. Detecting the impact of temperature on transmission of Zika, dengue, and chikungunya using mechanistic models. PLoS Negl Trop Dis. 2017. doi:10.1371/journal.pntd.0005568. Correction. 2022. doi:10.1371/journal.pntd.0010514.
30. Caldwell JM, LaBeaud AD, Lambin EF, et al. Climate predicts geographic and temporal variation in mosquito-borne disease dynamics on two continents. Nat Commun. 2021. doi:10.1038/s41467-021-21496-7.

<!-- page -->

## References continued

31. Bangladesh Bureau of Statistics. Population and Housing Census. 2022 Preliminary Report, Table 2.3, p. 6. July 2022.
32. Bangladesh Bureau of Statistics. Population and Housing Census. 2022 National Report, vol. I, Table 3.1.4, p. 43. November 2023.
33. Tierney L, Kadane JB. Accurate approximations for posterior moments and marginal densities. J Am Stat Assoc. 1986. doi:10.1080/01621459.1986.10478240.
34. Duan N. Smearing estimate: A nonparametric retransformation method. J Am Stat Assoc. 1983. doi:10.1080/01621459.1983.10478017.
35. Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. J Am Stat Assoc. 2007. doi:10.1198/016214506000001437.
36. Bracher J, Ray EL, Gneiting T, Reich NG. Evaluating epidemic forecasts in an interval format. PLoS Comput Biol. 2021. doi:10.1371/journal.pcbi.1008618. Correction. 2022. doi:10.1371/journal.pcbi.1010592.
37. Czado C, Gneiting T, Held L. Predictive model assessment for count data. Biometrics. 2009. doi:10.1111/j.1541-0420.2009.01191.x.
38. Künsch HR. The jackknife and the bootstrap for general stationary observations. Ann Stat. 1989. doi:10.1214/aos/1176347265.
39. Shahrin L, Sarmin M, Alam T, et al. Progression of dengue during an outbreak (2024) in Dhaka, Bangladesh: a hospital based longitudinal study. Lancet Reg Health Southeast Asia. 2026. doi:10.1016/j.lansea.2026.100809.
40. Biswas RSR, Moharar T, Karim MR, et al. Predominance of Den 2 and Den 3 serotypes during the 2025 dengue outbreak in Chattogram, Bangladesh: Implications for Public Health Preparedness. medRxiv. 2026. Preprint. doi:10.64898/2026.02.21.26346763.
41. Nath SD, Reaz S, Tanmoy AM, et al. Dengue serotype shifts and lineage dynamics at two hospitals in Bangladesh, 2019–2025: a retrospective genomic study. medRxiv. 2026. Preprint, v2. doi:10.64898/2026.12.24.26371404.
42. Roster K, Connaughton C, Rodrigues FA. Machine-Learning–Based Forecasting of Dengue Fever in Brazilian Cities Using Epidemiologic and Meteorological Variables. Am J Epidemiol. 2022. 191(10), 1803–1812. doi:10.1093/aje/kwac090.
43. Tangprasert S. Multi-Horizon Dengue Case-Count Forecasting in Thailand: Model Comparisons, Climate Utility, and Predictive Uncertainty. Forecasting. 2026. 8:128. doi:10.3390/forecast8060128.
44. Khamthong K, Phramrung K. Spatial representativeness matters for Climate-Driven Dengue Forecasting. PLoS Negl Trop Dis. 2026. 20:e0014270. doi:10.1371/journal.pntd.0014270.
45. Beal MRW, Osorio J, Ciuoderis K, Hernandez-Ortiz JP, Block P. Forecasting dengue: Evaluating the role of hydroclimate information in subseasonal to seasonal prediction. GeoHealth. 2025. 9:e2024GH001325. doi:10.1029/2024GH001325.
46. Campbell AM, Colón-González F, Quoc DK, et al. Performance evaluation of an operational dengue forecasting system (D-MOSS) in Vietnam. PLOS Glob Public Health. 2026. 6:e0005867. doi:10.1371/journal.pgph.0005867.
47. Johansson MA, Apfeldorf KM, Dobson S, et al. An open challenge to advance probabilistic forecasting for dengue epidemics. Proc Natl Acad Sci USA. 2019. doi:10.1073/pnas.1909865116.
48. Wu S, Meyer AG, Clemente L, et al. Ensemble approaches for short-term dengue fever forecasts: A global evaluation study. Proc Natl Acad Sci USA. 2025. 122:e2422335122. doi:10.1073/pnas.2422335122.
