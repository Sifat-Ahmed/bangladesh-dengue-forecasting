# Checking the forecast comparisons in v1.0.0

This note describes how to check the scores in the [released analysis](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/tree/v1.0.0). It covers the eight divisions on common target months at each of the three leads.

## Verification at commit 9432824

On 31 December 2026, the Windows run of `python scripts/reproduce_all.py --skip-pdf-bytes` completed with 103 tests passed and one artifact test deselected, all 35 generated CSVs passing the configured parity checks, 12,672 archived predictions matched, and 144 archived score rows reproduced. Ruff, formatting checks (40 files), and mypy (31 source files) also passed. This does not assert byte-identical regenerated tables on every platform; PDF byte verification was skipped.

Separately, `holdout/prepare_holdout.py` rebuilt the monthly inputs from the hash-verified upstream daily files in a scratch directory. The 472 division-month admission values reconciled to 59 national totals with zero discrepancy. All three generated monthly CSVs matched the stored files byte for byte. Repeated perturbation checks rejected the material contrast sign reversal and zero-crossing change from issue #14, and the NB2 median change inconsistent with its own fitted distribution from issue #12. These checks address software reproducibility, not prospective forecast validity. Follow-up tracked in [issue #6](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/issues/6).

The notes below describe earlier snapshots and their findings at the time of review; the converter failure recorded under v1.1.0 is resolved in the commit checked above.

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

## Follow-up verification for [v1.1.0](https://doi.org/10.5281/zenodo.25823281)

At commit `bfe62d4`, run `uv sync --frozen` followed by `uv run --frozen python scripts/reproduce_all.py --fetch --skip-pdf-bytes` from the repository root. This passed using the prepared inputs. The four manifests list 30 CSV outputs (12, 8, 6 and 4), although the success message still says 25.

Recomputing WIS from the seven quantiles in each [development forecast](../research/path_a_round2_2026_12_29/tables/predictions.csv) and [extension forecast](../research/path_a_round2_2026_12_29/tables/holdout_2026_dist.csv) reproduced the count and log scores across 14,784 and 4,368 rows respectively. The extension starts in November 2025. Filter to January through November 2026 for the one-month comparison above.

The [monthly results](../research/path_a_round2_2026_12_29/tables/r2_calibration_monthly_2026.csv) help explain the change in count WIS. In October 2026, centering lowered the history score by 357.70 admissions and the suitability score by 97.42. Both improved, but the difference between models shifted by 260.28 toward history. Over January through November, the suitability-minus-history difference changed from -33.56 to +14.60 on the count scale. On the log scale it stayed positive (+0.0020 and +0.0135). The underlying point fits for each model were unchanged.

**Daily inputs.** The [standalone converter](../research/path_a_round2_2026_12_29/holdout/prepare_holdout.py) failed on the pinned daily files after their hashes passed. The admissions and weather headers differ from those the script expects. An independent reconstruction using the source headers and the city-inclusive Dhaka series matched all 472 monthly admission counts and both ERA5 panels to the stored precision. [Issue #10](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/issues/10) tracks the converter failure separately.
