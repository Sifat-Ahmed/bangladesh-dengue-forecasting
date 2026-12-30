# Forecasting dengue admissions in Bangladesh

**Current applied manuscript · 29 December 2026 · Internal research review**

[Read the paper](manuscript.pdf) · [Editable text](manuscript.md) · [Response to the referee](RESPONSE.md) · [Forecast scores](tables/scores.csv) · [Model specification](COUNTS.md)

The three-horizon paper supersedes the September and 28 December drafts for this scientific review. The workshop abstract remains a separate earlier document. No paper or abstract has been submitted.

## Decision for the authors

The strongest contribution is a comparison of how much historical weather adds to recent admissions, how the answer changes with forecast lead, and how badly predictive intervals can fail after an unusual season. The 2023 calendar contrast cannot identify a serotype effect. It is a secondary diagnostic. The paper makes no recommendation to deploy these models.

| Mean division log RMSE | One month | Two months | Three months |
| --- | ---: | ---: | ---: |
| History | 0.672 | 1.035 | 1.249 |
| History plus suitability, humidity and wind | 0.638 | 1.043 | 1.313 |
| History with rolling penalty selection | 0.681 | 1.065 | 1.252 |
| Suitability with rolling penalty and lag selection | 0.635 | 0.985 | 1.352 |

The fitted comparison changes direction with lead and model choices. At three months, adding weather to NB2 reduced raw WIS by 70.7 and increased log WIS by 0.012. The NB2 climate intervals covered only 67.0% of outcomes at that lead. The scaled residual forecast put the August 2024 upper 95th percentile in Dhaka above 3.4 million. These results limit use for planning. See [the point estimates](tables/summary.csv) and [the paired WIS comparisons](tables/wis_paired.csv).

## Reproduce

Start at the directory containing `pyproject.toml`. Use the supplied extracted copy for experiments. The reference environment is Windows, CPython 3.13.15 and the system Times New Roman and Arial families. Rendering with other font versions can change PDF bytes. The numerical component does not use the font files. Use a clean Python 3.13 environment for an independent run. The first two commands are only needed to provision a new environment.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
$env:MYPYPATH = $env:PYTHONPATH
$Paper = 'research/path_a_2026_12_29'
.\.venv\Scripts\python "$Paper/verify.py"
```

The last command verifies source hashes and reproduces the study in temporary output folders. It compares all 12 analytical CSVs, the manifest, six graphic files, article text and PDF. It does not modify the supplied study. The release contains prepared ERA5 tables and requires no network after installation. To test the extracted review package, run the following commands in the same shell.

```powershell
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests research/review_2026_12_28/test_comparison.py $Paper
.\.venv\Scripts\python -m ruff check $Paper
.\.venv\Scripts\python -m ruff format --check $Paper
.\.venv\Scripts\python -m mypy $Paper
```

The full workspace suite also includes `research/paper_2026_12_28` in the pytest paths. Only the full workspace contains the prior narrative and graphics that those historical rendering tests require. The internal ZIP contains archived code and numerical inputs that are checked by earlier manifests. Run the specified paths for this version.

### Recreate the files in a working copy

The default verification above leaves published files alone. To rebuild or edit the work in a separate copy, run these steps in sequence. Each command writes to its own dated location. The first two rebuild the earlier input tables from local data and can be skipped if they are already verified. Keep the reference archive for comparing hashes.

```powershell
.\.venv\Scripts\python research/review_2026_12_28/comparison.py
.\.venv\Scripts\python research/paper_2026_12_28/build.py
.\.venv\Scripts\python "$Paper/build_revision.py"
.\.venv\Scripts\python "$Paper/artwork.py"
.\.venv\Scripts\python "$Paper/article.py"
.\.venv\Scripts\python "$Paper/typeset.py"
```

Edit [template.md](template.md) and [references.txt](references.txt) for durable changes. The article builder generates all four tables, checks reference numbering and selected claims, and recomputes mean division log RMSE, totals and WIS from the individual records. Changing the experiment requires reviewing all prose. The renderer uses explicit page breaks. Reinspect the layout after edits. Original acquisition instructions for ERA5 appear in [provenance.md](inputs/era5/provenance.md). That optional conversion downloads only checksum-pinned public source files.

## Files and definitions

- [points.csv](tables/points.csv) holds 23,232 rows across 44 specifications and three horizons. Within a model and lead, each of 22 target months includes eight divisions. `origin` is the last assumed available month, `admissions_cutoff` accounts for the simulated reporting lag, and `choice` records the meteorological lag rule and ridge penalty when applicable. `diagnostic` identifies the 2023 year marker. `year` in the data columns means target calendar year.
- [summary.csv](tables/summary.csv), [years.csv](tables/years.csv), [divisions.csv](tables/divisions.csv) and [sources.csv](tables/sources.csv) report errors by model, time, division and alternative admissions source. Every row of the main summary represents 176 observed values. The 528 forecast targets across leads reuse the same 176 outcomes.
- [probabilities.csv](tables/probabilities.csv) contains the seven quantiles, WIS on each scale, central 80% coverage and width. `point` is an unadjusted inverse prediction for ridge and a conditional mean for NB2. Use `q50` for a forecast median. `ncal` is the number of empirical residual draws, and `size` is the NB2 shape. A zero in either column indicates that the parameter does not apply. `pit` is a randomized count PIT for NB2 and a jittered observation rank for empirical forecasts.
- [scores.csv](tables/scores.csv), [coverage.csv](tables/coverage.csv) and [later.csv](tables/later.csv) summarize distributions, including mean absolute error of the median. The common later subset is October 2024–October 2025. Once 12 newer months are available the two residual windows agree.
- [paired.csv](tables/paired.csv) gives changes in mean division log RMSE for model minus comparator. Wins count the months with lower mean squared log error across divisions. [wis_paired.csv](tables/wis_paired.csv) gives mean score changes with climate versus history within a family. Both resample calendar-year blocks. The central ranges are descriptive.
- [diagnostics.csv](tables/diagnostics.csv) audits the earlier residuals, interval score composition and evaluation-set smearing calculation. The original 2023 sample includes 96 point errors and 88 valid intervals because the first month had no earlier residuals. [manifest.json](tables/manifest.json) records inputs, source code and output checksums.

### Predictor key

All ridge models except the two simple baselines use season, division and recent counts. `index` adds the monthly thermal × habitat transformation, relative humidity and lagged wind. `weather` uses six conventional weather variables. `aux` adds only humidity and wind. `thermal`, `rain`, `lograin`, `rawrain` and `linear` add the corresponding feature to those controls. `t_only`, `r_only` and `log_only` omit both controls. `daily` averages daily thermal suitability before combining it with monthly habitat. `distributed` includes the current and two earlier index values. See [design.py](design.py).

The prefix `cv_` identifies inner rolling selection. Lag patterns are additional months before the origin in temperature, rain, humidity and wind order. `main` is 0/0/0/1, `prior` is 1/2/0/1 and `shift` is 1/1/1/2. `paired` omits wind for product comparisons, `monthly_` uses equal district weights and `headquarters_` uses one ERA5 location per division. `older` shifts lags throughout. `imputed` withholds the origin month's weather and substitutes the same month of the prior year for the affected features. `lag_admit_` shifts both the admission training cutoff and admission features back one month.

## Sources and release conditions

The [aggregate source registry](../review_2026_12_28/inputs/sources.json), [bulletin checks](../review_2026_12_28/bulletin_index.csv), [boundary checks](../paper_2026_12_28/source_checks.csv), [census editions](inputs/population.md) and [ERA5 notes](inputs/era5/provenance.md) document the inputs and transformations. The [2023 fold file](../review_2026_12_28/paired_folds.csv) is a separate spatial diagnostic.

The [Mendeley release](https://data.mendeley.com/datasets/xmkrm5mpjt/1) lists CC BY 4.0. Credit Saha and Sahajee Prachi, their cited [Naher dataset](https://doi.org/10.17632/z5mvwrfgsz.1), Open-Meteo, GeoNames and the modified Copernicus data as detailed in the provenance note. The [earlier GitHub compilation](https://github.com/prottoy94/Machine_Learning_Project/tree/fdab7e07f8d6c2bf8c1af03f3c3789db4343d161) had no repository license identified in API metadata, no LICENSE or COPYING file in this revision and no permissions statement in its README when checked on 29 December 2026. Do not upload this internal archive to a public repository without resolving those rights. Review source-specific conditions for all inputs before release.

The authors should confirm institutional ethics status, contributor roles, affiliations, funding, competing interests, AI assistance disclosures and permission to distribute materials. An independent scientific review is still needed. The package is a research draft with previously inspected evaluation periods.
