# Checking the forecast comparisons in v1.0.0

This note describes how to check the scores in the [released analysis](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/tree/v1.0.0). It covers the eight divisions on common target months at each of the three leads.

## Point forecasts

Use [development points](../research/path_a_2026_12_29/tables/points.csv) for January 2024 through October 2025. Filter the [extension points](../research/path_a_round2_2026_12_29/tables/holdout_2026_points.csv) to January through November 2026. Match models on lead, target month and division and check that the observed counts agree. Each model and lead has 176 observations in the first period and 88 in the second.

For each division, take the square root of the average squared difference between log(1 + point) and log(1 + actual). Average the eight roots with equal weights. Subtract the history score from the suitability score before rounding. Negative changes favor suitability, which includes humidity and wind.

| Evaluation period | Lead in months | History | Suitability | Change |
| --- | ---: | ---: | ---: | ---: |
| Jan 2024 to Oct 2025 | 1 | 0.6716 | 0.6381 | -0.0335 |
| Jan 2024 to Oct 2025 | 2 | 1.0345 | 1.0429 | +0.0083 |
| Jan 2024 to Oct 2025 | 3 | 1.2490 | 1.3128 | +0.0638 |
| Jan to Nov 2026 | 1 | 0.6527 | 0.6729 | +0.0202 |
| Jan to Nov 2026 | 2 | 0.8339 | 0.8908 | +0.0569 |
| Jan to Nov 2026 | 3 | 0.8943 | 0.9268 | +0.0325 |

These comparisons use fixed ridge settings (`history` and `index`). The coefficients are refitted at each origin. The rolling variants (`cv_history` and `cv_index`) also reselect penalties, and the latter reselects lags. The [2026 paired results](../research/path_a_round2_2026_12_29/tables/holdout_2026_paired.csv) include both contrasts. All three fixed comparisons in 2026 have three-month block ranges spanning zero.

The result depends on the feature set. In the [2026 summary](../research/path_a_round2_2026_12_29/tables/holdout_2026_summary.csv), the prior-year substitution (`imputed`) scores 0.6425 at one month and humidity plus wind (`aux`) scores 0.8874 at three months. Both are below the corresponding history scores.

## Predictive distributions

Average the count-scale weighted interval score (WIS) over the same division-months. The choice of calibration changes the comparison even with identical fitted points. For January through November 2026 at one month, [the distribution summary](../research/path_a_round2_2026_12_29/tables/holdout_2026_dist_summary.csv) gives the following values.

| Ridge residual rule | History WIS | Suitability WIS | Change |
| --- | ---: | ---: | ---: |
| Scaled | 315.11 | 281.55 | -33.56 |
| Scaled and centered | 297.75 | 312.36 | +14.60 |

The [rolling calibration code](../research/path_a_round2_2026_12_29/holdout_2026.py) uses the latest 12 available monthly errors through the forecast origin. For January, February and March 2025 targets at leads one, two and three respectively, the window already consists entirely of 2024 errors. A comparison across evaluation periods changes several things at once, including the training sample and epidemic trajectory.

## Scope of the reproduction check

The [portable runner](../scripts/reproduce_all.py) verifies input hashes, rebuilds the tables from the prepared inputs, and compares the archived predictions with the released scores. Its numerical comparisons allow tolerances. The [holdout hashes](../research/path_a_round2_2026_12_29/holdout/hashes.json) also list the upstream daily files. Rebuilding the monthly holdout inputs from those daily sources is a separate provenance check.
