# Monthly prediction of dengue admissions in Bangladesh

**28 December 2026 · Internal research review**

[Full paper](manuscript.pdf) · [Editable paper](manuscript.md) · [AI4DPH abstract](AI4DPH.pdf) · [Editable abstract](AI4DPH.md) · [Author checklist](SUBMISSION.md)

This revision evaluates what information is useful for predicting the following month's reported hospital admissions. It adds a time-based comparison to the earlier experiment that predicted a division during 2023 using observations from seven others. The two designs answer different questions. The December drafts here supersede the earlier workshop draft for review. No submission has been made.

## What changed the interpretation

Across the eight divisions, 22 target months from January 2024 through October 2025 covered 171,076 reported admissions. Each model refit used prior months only. We averaged the division-specific root mean squared errors of log(1 + admissions). Lower values are better.

| Comparison | Mean log RMSE | Mean absolute error in admissions |
| --- | ---: | ---: |
| Previous month | 1.162 | 551 |
| Same month a year earlier | 1.550 | 1,497 |
| Recent admissions, division and season | 0.672 | 313 |
| History plus conventional weather | 0.688 | 291 |
| History plus climate suitability, humidity and wind | 0.638 | 290 |
| Same inputs with weather delayed another month | 0.717 | 330 |
| History and suitability with a retrospective 2023 indicator | 0.733 | 301 |

**History was the strongest clear improvement.** Adding suitability reduced mean log RMSE by 0.034 and improved 13 of 22 months. The middle 95% of paired changes ranged from −0.089 to +0.021 over 4,000 synchronized three-month block resamples. This is a descriptive range from a short record. The apparent gain disappeared under the later availability assumption. Conventional weather reduced absolute errors in admissions while increasing log error slightly.

**Treat serotype as exploratory.** Adding the annual indicator to history and suitability raised mean log RMSE by 0.095, with a resampling range of −0.021 to +0.221. In the separate [2023 comparison](../review_2026_12_28/paired_folds.csv), the same addition helped four divisions and hurt four. The reference indicator is identical to marking the year 2023. Eight divisions share this transition. A single transition cannot identify a serotype effect.

**Next scientific step.** Record each release date and archive the data actually available at prediction time. Declare a forecast issue date, horizon, revisions policy, primary score and comparators before observing targets. Save the forecasts before outcomes are released. Obtain dated regional serotype counts with denominators and multiple changes before fitting a hierarchical serotype component. The periods examined here have already been used for research.

## Data and traceability

- [Source notes](../review_2026_12_28/EVIDENCE.md), [subset provenance](../review_2026_12_28/inputs/sources.json), [earlier bulletin log](../review_2026_12_28/bulletin_index.csv) and [six targeted checks](source_checks.csv) identify the original, extracted and archived evidence. These checks overlap. They are not an exhaustive audit. The original reports are excluded from the archive.
- The daily series uses the [Saha and Sahajee Prachi release](https://doi.org/10.17632/xmkrm5mpjt.1), which credits [Naher](https://doi.org/10.17632/z5mvwrfgsz.1). The release subsets are date-filtered and newline-normalized. The [original compilation](https://github.com/prottoy94/Machine_Learning_Project/tree/fdab7e07f8d6c2bf8c1af03f3c3789db4343d161) supplies the comparison series and point weather. The weather covariates are identical across admissions reconstructions. Use of the internal copy does not establish public redistribution rights.
- The primary series uses printed Rajshahi subtotals in July and August 2023 and July 2024 totals through the 28th plus three daily reports. The sums match all 46 national monthly increments. The reverse reconstruction uses 1 August as a sensitivity only. Agreement in the aggregate cannot establish the accuracy of every division.
- The [WHO bulletin](https://cdn.who.int/media/docs/default-source/searo/whe/wherepib/2026_23_searo_epi_bulletin.pdf#page=2) supports DENV-2 having the largest reported 2025 share. The [Chattogram preprint](https://doi.org/10.64898/2026.02.21.26346763) adds local evidence. Sampling and overlap remain uncertain. An annual label inferred later is unsuitable as a contemporaneous prediction input.
- The model panel ends in October 2025. Later national data in the original input lock and the source comparison serve verification purposes. The [earlier review](../review_2026_12_28/REVIEW.md) records the separate December 2026 surveillance update. No 2026 outcomes enter these models.

## Read the outputs

Start with `source=forward` and `period=evaluation` in predictions. The other sources are `reverse` and `original`. The year 2023 provided prior errors for empirical prediction bands. The first calibration month has no earlier residuals. Rows with `diagnostic=True` use retrospective annual labels.

| File | What it contains |
| --- | --- |
| [panel.csv](tables/panel.csv) | Three reconstructions, each with 46 months × eight divisions |
| [predictions.csv](tables/predictions.csv) | Actual and predicted admissions and rolling 80% bands by month, division, source and model |
| [scores.csv](tables/scores.csv) | Model comparison, bias and interval metrics for 176 observations per model and source |
| [years.csv](tables/years.csv) and [divisions.csv](tables/divisions.csv) | Year and division breakdowns, including coverage and width |
| [paired.csv](tables/paired.csv) | Model minus comparator, two-, three- and six-month blocks, negative values favor the first model |
| [scenarios.csv](tables/scenarios.csv) | Ten months in 2025 under switch values 0, 0.5 and 1, refitting through the prior month |
| [manifest.json](tables/manifest.json) | Analysis hashes linked to the original [input lock](../../config/input_hashes.json) |
| [Figures](figures/) | Two charts, each as print-resolution PNG and editable SVG |

## Rebuild from the project root

Use an extracted working copy to preserve the supplied outputs. These commands use PowerShell and Python 3.13 on Windows. The reference build used 3.13.15. The PDF renderer uses the installed Times New Roman and Arial families in the Windows Fonts directory. The numerical analysis does not use those fonts. The first install requires a package index or an equivalent local cache. The subsequent analysis runs offline.

```powershell
py -3.13 -m venv .venv
$Python = '.\.venv\Scripts\python.exe'
$Paper = 'research/paper_2026_12_28'
$Review = 'research/review_2026_12_28'
& $Python -m pip install -r "$Paper/requirements-paper.txt"
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
$env:MYPYPATH = $env:PYTHONPATH
& $Python "$Review/comparison.py"
& $Python "$Paper/build.py"
& $Python "$Paper/figures.py"
& $Python "$Paper/check_text.py"
& $Python "$Paper/layout.py"
& $Python -m pytest -q -p no:cacheprovider tests "$Review/test_comparison.py" $Paper
& $Python -m ruff check $Paper
& $Python -m ruff format --check $Paper
& $Python -m mypy $Paper
```

The comparison script regenerates five source and spatial comparison files. The new build verifies input hashes, produces seven CSVs and records the manifest. Figures read the regenerated tables. The numerical check compares all five printed tables and selected prose claims to the underlying results and checks reference numbering. The renderer typesets the edited Markdown, including explicit page breaks. If inputs or design change, the authors must revisit interpretation and citations. The text is not generated automatically.

**Verification on 28 December.** All 34 collected tests passed. Ruff checks and formatting passed, as did mypy on the nine revision modules and eleven configured package files. Regeneration in empty output directories reproduced the five comparison files, seven CSVs, analysis manifest, four graphics and two PDFs byte-for-byte on the reference machine. All 12 pages were inspected. The original results and September paper still match both frozen manifests. Binary identity across machines can depend on the fonts and software builds.

**Scope of the internal archive.** It contains the analysis dependencies, aggregate inputs, comparison scripts, tests, review drafts and outputs needed for the commands above. Earlier notes may refer to historical material available only in the full workspace. The original v0.6.1 package API and September manuscript are unchanged. The archive is for the research team. Verify reuse terms before distributing data or code externally.
