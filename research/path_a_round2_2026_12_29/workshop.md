# Forecasting dengue admissions in Bangladesh with weather and recent counts

## Aims

We asked whether weather improved forecasts of dengue hospital admissions beyond recent admissions and seasonality in Bangladesh. We compared forecasts for the same months at three lead times and examined whether gains in point accuracy translated into useful prediction intervals.

## Background

Fuad and colleagues [1] forecast dengue across 11 districts at one to six months, tested removal of weather and serotype inputs and reported poor outbreak coverage. Khondaker and Kamrujjaman [2] examined adding recent cases to weather models for Dhaka and Barishal. In a national monthly preprint, Shafin [3] found no clear gain from adding weather to history and seasonality. In weekly data, Islam and colleagues [4] found smaller errors without weather.

Rahman and Mohammed [5] released rolling forecasts with alternative weather inputs across eight divisions. We focus on whether the value of weather changes with data delays, the error measure and the way past errors are used to construct prediction intervals.

## Data and methods

We reconstructed monthly admissions for eight divisions from January 2022 through October 2025 using an extraction of Directorate General of Health Services bulletins [6]. The compilers checked their data against an earlier release [7]. We differenced cumulative counts within each year, included Dhaka city hospitals once and checked national totals. We used daily weather at one point per division [8] and checked these records against NASA POWER.

For each target month from January 2024 through October 2025 we fitted separate ridge regressions one, two and three months ahead. Training ended at the forecast origin. The models used division, annual and semiannual harmonics, the most recent log count and the six-month mean of log counts. We transformed counts as log(1 + admissions). We added humidity, wind and an index combining a temperature response based on mosquito traits [9] with a rainfall response peaking at 300 mm per month. Temperature, rainfall and humidity came from the forecast origin and wind from the preceding month. We also shifted all four inputs back one month. A comparison model used the four weather variables and squared temperature and humidity.

We compared a fixed ridge penalty of 10 with rolling selection of penalties and weather lags on earlier forecasts. At each origin, we used up to 12 earlier target months with known outcomes. History models used the same penalty grid of 1, 10 and 100.

We averaged division-specific log root mean squared errors (RMSEs). We resampled three-month blocks within years 4,000 times, keeping divisions together. For prediction intervals we pooled signed log errors from past forecasts after scaling by division. We examined the effect of centering those errors at their median.

We also fitted penalized negative binomial models (NB2) with population offsets and compared count and per-capita history predictors. We selected slope prior precision on earlier forecasts and calculated predictive quantiles at the fitted parameters. We evaluated predictive quantiles using the weighted interval score (WIS) [10]. We rescored archived ridge, random forest and XGBoost forecasts [5] for the same previously examined months.

<!-- page -->

## Results

The evaluation covered 171,076 admissions and 176 division-months per horizon. Adding suitability to the fixed model reduced one-month mean squared log error in 13 of 22 months. The change in log RMSE was −0.0335 (central 95% block range −0.0977 to +0.0005). With older weather the gain disappeared.

**Table 1. Mean division log RMSE by lead time**

{{short_table}}

*All models include recent admissions. Lower values indicate smaller errors.*

At one month the tuned difference was −0.046 (−0.088 to −0.022). Part of the larger gap arose because tuning worsened the history benchmark. At two months the tuned difference was −0.080 (−0.288 to +0.068). At three months it was +0.100 (+0.009 to +0.181).

Centering past errors reduced one-month suitability WIS from 238 to 192 admissions and raised coverage of nominal 80% intervals from 77.3% to 79.0%. In Dhaka the January 2024 upper limit still exceeded 14,000 admissions against 503 observed. All calibration errors then came from the 2023 outbreak season. In NB2 with per-capita lags and tuned slope penalties, weather reduced three-month WIS from 982 to 676 admissions. Coverage with weather was 71.6% and predicted means exceeded total admissions by 120%.

In archived one-month ridge forecasts [5,11], weather from the ERA5 reanalysis reduced mean absolute error by 122 admissions but raised mean division log RMSE by 0.028. Weather from the original panel and from MERRA-2 reduced both errors. All three sources increased mean absolute error for both tree models.

## Conclusion

The apparent benefit of weather depended on the model, weather source and error measure. Lower scores at longer leads coexisted with substantial overprediction. Prospective evaluation across new seasons is needed before these forecasts can guide hospital planning.

## References

{{short_refs}}
