# Do weather and serotype changes improve monthly predictions of dengue admissions in Bangladesh?

## Abstract

**Background.** A hospital planner may already know last month’s admissions when a weather summary or a serotype report arrives. We examined how much those additional data contributed to predictions across Bangladesh’s eight divisions.

**Methods.** We reconstructed monthly reported hospital admissions from January 2022 through October 2025 and compared them with a second compilation. At each of 22 monthly prediction dates from January 2024 onward, we refitted ridge regressions using earlier observations. Comparators included persistence, seasonal persistence and a regression with seasonality, division and recent admissions. We averaged the root mean squared error (RMSE) of log(1 + admissions) across divisions. We examined weather reporting delays and evaluated a retrospective serotype indicator separately.

**Results.** Across 176 division-months, the history model had mean log RMSE of 0.672, compared with 1.162 for persistence. Adding a nonlinear climate suitability index with humidity and wind yielded 0.638. The paired change was −0.034, with a 95% block resampling range of −0.089 to +0.021. Delaying weather by one month raised error to 0.717. The suitability model underestimated the 2024 total by 14.9% and overestimated January to October 2025 by 23.6%. Adding the annual serotype indicator increased mean log RMSE by 0.095 for this model. In a separate 2023 spatial analysis, the indicator helped four divisions and hurt four once recent admissions were included.

**Conclusions.** Recent admissions provided a useful benchmark. The modest improvement associated with timely climate inputs was sensitive to observation lag and uncertain across months. One shared serotype transition could not distinguish a biological effect from other events in 2023. A prospective comparison needs dated input releases and multiple transitions.

**Keywords**  Dengue, Bangladesh, admissions, time series, surveillance, climate, serotype

## Introduction

Bangladesh’s 2023 dengue epidemic reached far beyond Dhaka. National surveillance and district maps show large differences in burden across locations and seasons [1,2]. These differences create two distinct prediction problems. A planner allocating resources across hospitals needs errors in counts. A surveillance team comparing very different divisions also needs a measure that weights each division equally. We report both and examine when they point to different decisions.

<!-- page -->

## Previous work and study question

Dhaka studies have examined lagged weather and the interaction between temperature and daily variation [3,4]. At a different time scale, Hossain and colleagues used seasonal climate to predict annual incidence across Bangladesh [5]. Khondaker and Kamrujjaman compared weather inputs with and without a one-month case lag in Dhaka and Barishal over the same 2022 to 2025 period used here [6]. A nationwide weekly study by Haque and colleagues identified recent admissions as particularly informative, while the advantage of district-level aggregation over strong comparators remained uncertain [7].

In Singapore, Finch and colleagues combined climate and serotype information using more than two decades of weekly observations [8]. Bangladesh offers a different test. A shift to DENV-2 in 2023 was documented in clinical samples and in later surveillance summaries [9,10]. A national indicator of that change varies little in a short panel. Testing its value requires a credible admissions baseline and an explicit account of which dates contribute independent information.

We asked three questions. How well does a model using recent admissions predict the following month? Does weather add useful information when its availability changes? Finally, does an apparent gain from a common serotype indicator persist when the comparator also uses recent admissions? We repeated the analyses across alternative reconstructions to assess dependence on reporting discrepancies.

## Methods

### Surveillance sources and geography

The unit was the division-month. The eight divisions were Barishal, Chattogram, Dhaka, Khulna, Mymensingh, Rajshahi, Rangpur and Sylhet. Each contributed 46 months. The endpoint was reported admissions by hospital location. Patients can cross administrative boundaries, and admission counts depend on care seeking, referral and reporting. They cannot establish population incidence or the number of unique infections.

Our primary series used an extraction of Directorate General of Health Services (DGHS) bulletins published by Saha and Sahajee Prachi [11], extending earlier work by Naher [12]. We included the Dhaka row that combines city hospitals and the rest of the division and discarded its overlapping alternative. We differenced consecutive month-end cumulative totals within calendar years and used January totals directly. These increments can include retrospective adjustments.

The comparison series came from a fixed revision of a public data repository [13]. We aggregated its daily data and compared the resulting monthly division counts against the supplied monthly panel. To investigate disagreements we linked the four largest absolute daily differences to original releases. This targeted check cannot estimate the error rate in unexamined reports.

<!-- page -->

### Resolving inconsistent reports

We matched file hashes for 56 month-end reports from January 2022 through August 2026 and located the extracted national totals in their text. Only the first 46 months entered this study. In July and August 2023, Rajshahi district rows exceeded the printed cumulative division subtotals by nine. The primary series used the printed subtotals of 1,056 and 4,163. We retained the district sums for a separate spatial sensitivity analysis.

The last three reports in July 2024 supplied daily counts by division but lacked cumulative division totals. For the primary series, we added the daily figures for 29, 30 and 31 July to the 28 July cumulative values. For a sensitivity analysis we subtracted the 1 August daily counts from that day’s cumulative values. Only the first method uses information dated by the July cutoff. Both reconstructions were checked against the printed national totals. We never allocated a national discrepancy in proportion to division size.

### Weather and nonlinear suitability

The weather panel [13] provided temperature, precipitation, relative humidity and wind speed. A comparison with NASA POWER [14] matched 52,640 overlapping daily values across eight city points and four variables. These checks assess correspondence at the sampled locations. A city point may poorly represent weather across a division. We retained monthly temperature, humidity and wind and summed complete daily precipitation records into millimetres per month.

The weather specification included temperature, monthly rainfall, humidity, wind and squared temperature and humidity. We lagged the first three variables by one month and wind by two. The delayed specification increased each lag by one month, including during fitting. The delay is a sensitivity analysis because historical provider release times were unavailable.

The alternative specification retained linear humidity and wind and added log(1 + T × H), where T denotes thermal suitability and H denotes rainfall habitat. We used H = 30 + R exp(−R/300), with monthly rainfall R in millimetres. This response peaks at 300 mm and has a positive dry-weather baseline. Both values were fixed modeling assumptions.

Following trait-based work [15,16], T was the square root of the product of squared biting rate, two transmission probabilities, survival through incubation, fecundity, egg-to-adult survival and development rate, divided inside the root by cubed adult mortality. Mortality was inverse lifespan. The inherited pathogen development coefficient was 0.0000665, compared with 0.0000656 in the cited trait table [16]. We interpret the resulting hybrid index as a predictor with no locally estimated transmission scale.

<!-- page -->

### Models and prediction dates

We predicted log(1 + admissions) using pooled ridge regression with an unpenalized intercept, penalized division indicators and sine and cosine terms for the first two annual harmonics. The history predictors were the previous month’s transformed count and the mean of the six preceding transformed counts. Ridge fits standardized predictors within the training window and used a penalty of 10, inherited from the earlier fixed comparison. Predictions were clipped to the log range 0 to 20 and transformed by exponentiating and subtracting one. This gives point predictions without a correction for retransformation bias.

We used an expanding training window [17]. The first six months initialized admission history. The first fit used July through December 2022 and predicted January 2023. At every origin we updated observations and fitted only through the preceding month. The 12 predictions per division in 2023 initialized the interval estimates. We evaluated January 2024 through October 2025. All these years had been examined in earlier work. The design tests historical performance under assumed availability of the preceding month’s records.

We compared last month’s count, the same month one year earlier, a ridge model with admission history, and a weather regression without history. We then added weather or suitability with humidity and wind to the history model. Inputs and penalties were fixed across the three versions of the admissions panel.

### Errors, uncertainty and calibration

The primary measure was the arithmetic mean of eight division-specific log RMSEs. Secondary measures were mean absolute error (MAE) in admissions and aggregate percentage bias, calculated as 100 times the difference between predicted and observed totals divided by the observed total. For a paired change, we subtracted the comparator’s error. A negative change favors the added predictor.

For each model pair we drew 4,000 circular block resamples of the 22 target months [18]. We sampled three-month blocks with replacement, wrapped the final month to the first, retained all divisions and both models together and truncated each sample to 22 months. We recomputed the paired change and report the 2.5th and 97.5th percentiles. We repeated this with two- and six-month blocks. With a short, nonstationary record these ranges describe sensitivity to the months sampled. They condition on existing predictions and exclude uncertainty from model selection.

For each model, we pooled absolute log errors from strictly earlier origins across divisions. We used the ordered residual at rank ceil[0.8 × (n + 1)] to form symmetric bands around the log prediction, then back-transformed and truncated the lower limit at zero. We report coverage, mean width and the 80% interval score, equal to width plus ten times the distance outside the interval [19]. Dependence and changes in incidence preclude a coverage guarantee.

<!-- page -->

### Serotype scenarios and conditional spatial comparison

We coded the national switch as zero in 2022, one in 2023 and zero in 2024. A Dhaka hospital cohort supports DENV-2 circulation in 2024 [20]. WHO later reported that DENV-2 had the largest share in 2025 (48.5%) and DENV-3 accounted for 80.4% in 2026 as reported in November [10]. A 2025 Chattogram cohort also identified frequent DENV-2 monoinfection [21]. Those sources differ in geography and sampling. We treated continuation in 2025 as the reference scenario and repeated the comparison at 0.5 and 1. The midpoint is an intermediate covariate value. We used no 2026 admissions in model fitting or scoring.

These annual labels were retrospective. In each scenario we used the same label in earlier training observations and the target month within 2025. We examined changes relative to the corresponding regression without the label. The 2023 predictions used to initialize interval calculations had no switch variation in 2022 training data.

In a separate spatial comparison, we fitted seven divisions through December 2023 and predicted the remaining division throughout 2023. We used its 2022 history, assigned the mean training division effect, and fed back its own predictions. Other divisions contributed concurrent admission records. We compared each fixed regression with and without the switch and summarized the eight paired differences by their mean and sample standard deviation (SD). The overlapping training sets and common switch make these folds dependent.

## Results

### Admissions and reporting differences

The reconstructed panel contained 554,637 reported admissions. The original compilation’s 11,200 daily rows aggregated exactly to its 368 monthly values. Its national sums nevertheless differed from the separate national series in 29 of 46 months. The primary reconstruction matched all 46 monthly national increments. The two panels differed in 108 division-months.

**Table 1. Largest absolute daily differences with both sources available**

| Report date | Division | Original | DGHS report | Report detail |
| --- | --- | ---: | ---: | --- |
| 28 Jul 2023 | Chattogram | 390 | 61 | 26 public + 35 private |
| 27 Sep 2022 | Dhaka | 35 | 335 | 320 city + 15 outside |
| 4 Jul 2023 | Dhaka | 192 | 491 | 429 city + 62 outside |
| 11 Oct 2022 | Dhaka | 231 | 484 | 462 city + 22 outside |

Each release supported the newer extraction. Among 11,104 comparable division-days, 210 differed. Twelve missing dates account for 96 unavailable comparisons. The total for July 2024 was 2,669 under both boundary reconstructions. They differed by three admissions in opposite directions for Chattogram and Mymensingh, with compensating differences in August.

<!-- page -->

### One-month-ahead performance

The 22 target months contained 171,076 admissions across 176 division-months. A regression using recent admissions, seasonality and division reduced mean log RMSE by 0.490 relative to last month’s count and by 0.879 relative to the same month a year earlier. The latter baseline copied much of the exceptional 2023 epidemic into 2024.

**Table 2. One-month predictions from January 2024 through October 2025**

| Model | Log RMSE | MAE | Bias | Coverage | Width | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Last month | 1.162 | 551 | −7.7% | 86.9% | 5,159 | 5,253 |
| Same month last year | 1.550 | 1,497 | +123.9% | 90.9% | 38,522 | 38,742 |
| History | 0.672 | 313 | +7.4% | 93.2% | 2,873 | 2,901 |
| Weather | 0.862 | 431 | +9.3% | 94.9% | 7,047 | 7,314 |
| History + weather | 0.688 | 291 | +2.6% | 90.9% | 2,579 | 2,606 |
| History + suitability | 0.638 | 290 | +0.9% | 90.3% | 2,229 | 2,261 |
| History + delayed weather | 0.763 | 357 | −2.2% | 88.1% | 2,635 | 2,705 |
| History + delayed suitability | 0.717 | 330 | +3.6% | 90.3% | 2,837 | 2,864 |

*Log RMSE averages division-specific errors. MAE, mean interval width and mean interval score are in admission units. Coverage is empirical for nominal 80% bands. Lower scores favor narrower bands with smaller penalties for misses. All ridge models include division and season.*

![Reported monthly admissions and one-month predictions](figures/trajectory.png)

**Figure 1. Reported admissions and sums of division predictions.** Each point combines eight divisions. The vertical divider marks the start of 2025. The suitability model predicted 25,056 admissions in October 2024 against 30,879 reported. In August 2025 it predicted 19,398 against 10,496 reported.

The suitability model’s aggregate bias of +0.9% concealed underprediction of 14.9% in 2024 and overprediction of 23.6% in January to October 2025. Its 80% bands covered 159 of 176 observations. Six observations exceeded the upper limit. The high coverage and wide intervals limit their use for planning.

<!-- page -->

### Sensitivity to timing, source and place

Adding the nonlinear suitability specification to history reduced mean log RMSE by 0.034. Its three-month block range included zero. Two- and six-month blocks gave ranges of −0.090 to +0.022 and −0.083 to +0.014. The model had lower mean squared log error across divisions in 13 of 22 months. Delaying weather by one additional month increased its error relative to history by 0.045.

![Changes in mean division log RMSE and block resampling ranges](figures/paired_changes.png)

**Figure 2. Incremental error of weather inputs.** Points show changes relative to the history model. Horizontal lines show the central 95% of three-month block resamples. Values left of zero favor the added information. The two delayed models use weather from at least two months before the target.

The direction of the suitability comparison was unchanged with the original admissions panel (0.655 versus 0.690) and with the August-based reconstruction (0.638 versus 0.671). Timely suitability reduced log error in six divisions. The larger Dhaka count error illustrates why the ranking on the log scale does not directly specify hospital capacity.

**Table 3. Division-specific performance across 22 months per division**

| Division | Admissions | History | + Weather | + Suitability | Suitability MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Barishal | 26,001 | 0.642 | 0.590 | 0.600 | 368 |
| Chattogram | 25,535 | 0.517 | 0.475 | 0.400 | 225 |
| Dhaka | 89,604 | 0.412 | 0.484 | 0.407 | 1,128 |
| Khulna | 13,545 | 0.590 | 0.647 | 0.518 | 264 |
| Mymensingh | 5,283 | 0.543 | 0.624 | 0.571 | 69 |
| Rajshahi | 8,244 | 0.971 | 0.941 | 0.923 | 209 |
| Rangpur | 2,297 | 0.782 | 0.730 | 0.691 | 40 |
| Sylhet | 567 | 0.915 | 1.017 | 0.994 | 14 |

*The three central model columns report log RMSE. Both additions include admission history. The last column reports mean absolute error in admissions with suitability.*

<!-- page -->

### Incremental value of the annual switch

In the rolling evaluation, adding the switch under the continuity scenario increased log RMSE by 0.045 with weather and history (block range −0.064 to +0.162) and by 0.095 with suitability and history (−0.021 to +0.221). In January to October 2025 alone, all three switch assumptions increased error in both history-adjusted models. The changes ranged from +0.011 to +0.041. Without history, the rolling weather model’s change across the full evaluation was +0.327. Across the full 22 months, the switch failed to improve either model with history.

**Table 4. Effect of adding the switch in the 2023 spatial comparison**

| Predictors beyond season and division | Original | Reconstructed | Improved |
| --- | ---: | ---: | ---: |
| Weather | −0.407 (0.480) | −0.404 (0.482) | 5 of 8 |
| Weather and history | +0.048 (0.333) | +0.038 (0.337) | 4 of 8 |
| Suitability | −0.426 (0.511) | −0.420 (0.513) | 5 of 8 |
| Suitability and history | +0.020 (0.405) | +0.010 (0.401) | 4 of 8 |

*Entries are paired changes in log RMSE, mean (SD). Negative values favor the switch. The last column counts improved divisions in the reconstruction. Using district sums in place of the two printed subtotals changed each reconstructed mean by less than 0.001.*

With admission history, both specifications improved in Barishal, Chattogram, Khulna and Rajshahi and worsened in the remaining divisions. The switch exactly identified the year 2023. A generic indicator for that year produces the same model.

## Discussion

Recent admissions explained much of the apparent advantage of a serotype indicator in a short spatial comparison. In the more demanding monthly evaluation, timely weather combined through a nonlinear index yielded a modest improvement over history. An extra month of delay erased that advantage. These results help distinguish two decisions for a surveillance team. It can first benchmark a model that uses records already collected, then measure whether obtaining timely weather would change errors enough to justify the additional work.

The difference between weather models also depended on the loss function. Adding conventional weather terms reduced MAE from 313 to 291 while increasing mean log RMSE from 0.672 to 0.688. Count errors give large outbreaks more influence. A health service needs to specify the importance of missing surges relative to errors during quieter periods before selecting a model.

Our results reinforce the value of recent admissions observed in weekly Bangladeshi forecasts [7]. The surveillance unit, forecast horizon and aggregation differ, so error magnitudes are not directly comparable. The gains reported for Singapore [8] arose in a much longer series with repeated changes in circulating serotypes. A national year indicator in Bangladesh provides less information. Hospital samples collected during an outbreak also cannot be assumed available before it begins.

<!-- page -->

### What one transition can tell us

The contrast between the two evaluations is informative. In the spatial analysis, the regression could learn the average size of the 2023 shock from seven divisions in that same year. In the monthly analysis, a coefficient learned from that year had little opportunity to generalize. Both results are compatible with an important role for serotype dynamics. Neither establishes how much dated serotyping would improve a real forecast.

### Limitations and next evaluation

The two admission compilations share the underlying reporting system. Agreement supports the reconstruction but cannot identify changes in care seeking, missing reports or changes to previous months. We used historical weather values and did not recover the exact data versions available at issue time. The 22 origins span fewer than two complete seasonal cycles. Large errors in a single epidemic can dominate the comparisons. The bands pooled divisions with different reporting volumes and inherited large errors from 2023.

A prospective study could follow the example of shared dengue forecast evaluations [22]. It should record input publication dates, issue predictions before the target month and retain subsequent revisions. Reporting prediction intervals by division and season would show whether a resource planner can use them. Dated serotype counts, denominators and sampling sites across multiple transitions would permit a more direct test of the proposed biological mechanism.

## Conclusion

Recent admission history consistently improved on simple persistence. A nonlinear climate predictor showed a small and uncertain advantage when the most recent weather was available. The apparent gain disappeared with a one-month delay. The evidence did not support adding a single annual switch indicator to the history-adjusted models.

## Data, code and disclosures

The analysis uses aggregate secondary data [11–14]. The accompanying research package includes the offline comparison code, dated source checks, predictions and evaluation tables. Redistribution of upstream data remains subject to source terms. No individual-level data entered the models.

The research team must confirm the applicable institutional ethics determination, authorship, funding, competing interests and release permissions before submission. OpenAI Codex assisted with coding, analysis checks, literature searches and drafting. Author review and approval are pending.

<!-- page -->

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
11. Saha D, Sahajee Prachi P. Daily district-level dengue hospitalisations, deaths and ERA5 weather in Bangladesh, 2022–2026. Mendeley Data, V1. 2026. doi:10.17632/xmkrm5mpjt.1.
12. Naher N. An empirical study of dengue outbreaks in Bangladesh using visibility graph and feature-ranking analysis. Mendeley Data, V1. 2026. doi:10.17632/z5mvwrfgsz.1.
13. prottoy94. Machine_Learning_Project. GitHub. Revision fdab7e07f8d6c2bf8c1af03f3c3789db4343d161. github.com/prottoy94/Machine_Learning_Project.
14. NASA POWER. Daily API documentation. power.larc.nasa.gov/docs/services/api/temporal/daily/.
15. Mordecai EA, Cohen JM, Evans MV, et al. Detecting the impact of temperature on transmission of Zika, dengue, and chikungunya using mechanistic models. PLoS Negl Trop Dis. 2017. doi:10.1371/journal.pntd.0005568. Correction. 2022. doi:10.1371/journal.pntd.0010514.
16. Caldwell JM, LaBeaud AD, Lambin EF, et al. Climate predicts geographic and temporal variation in mosquito-borne disease dynamics on two continents. Nat Commun. 2021. doi:10.1038/s41467-021-21496-7.
17. Hyndman RJ, Athanasopoulos G. Forecasting: Principles and Practice. 3rd ed. OTexts. 2021. Section 5.10, time series cross-validation. otexts.com/fpp3/tscv.html.
18. Politis DN, Romano JP. A circular block-resampling procedure for stationary data. Stanford University, Department of Statistics. Technical report EFS NSF 370. 1991. purl.stanford.edu/xh812zd4638.
19. Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. J Am Stat Assoc. 2007. doi:10.1198/016214506000001437.
20. Shahrin L, Sarmin M, Alam T, et al. Progression of dengue during an outbreak (2024) in Dhaka, Bangladesh: a hospital based longitudinal study. Lancet Reg Health Southeast Asia. 2026. doi:10.1016/j.lansea.2026.100809.
21. Biswas RSR, Moharar T, Karim MR, et al. Predominance of Den 2 and Den 3 serotypes during the 2025 dengue outbreak in Chattogram, Bangladesh: Implications for Public Health Preparedness. medRxiv. 2026. Preprint. doi:10.64898/2026.02.21.26346763.
22. Johansson MA, Apfeldorf KM, Dobson S, et al. An open challenge to advance probabilistic forecasting for dengue epidemics. Proc Natl Acad Sci USA. 2019. doi:10.1073/pnas.1909865116.
