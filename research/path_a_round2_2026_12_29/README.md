# Does weather improve dengue forecasts in Bangladesh?

**Applied study with literature review · 30 December 2026 UTC · Internal review**

[Journal draft](manuscript.pdf) · [Editable text](manuscript.md) · [Literature review](LITERATURE.md) · [Referee response](RESPONSE.md) · [Anonymous AI4DPH abstract](AI4DPH.pdf) · [Source terms](SOURCES.md)

## Review on 30 December

The [literature note](LITERATURE.md) includes a publication check and all nine one-month weather comparisons. Table 7 defines lags from the forecast origin. Both summaries explain how the model and weather source affect the comparison. The workshop reports its numerical findings under Results. [The current renderer](press.py) now prepares both PDFs with left-aligned references and justified prose. Prior archives and the historical renderer remain unchanged.

## Literature revision

The 23-page journal draft contains seven tables, three figures and 48 references. [The review note](LITERATURE.md) explains how earlier work changes the interpretation. It links to the 182-record search, source checks, citation changes and [scores for previously archived forecasts](evidence/matched_scores.csv). Table 7 uses the same dates as the main study. The eight original second-round results tables are unchanged. The original 19-page draft remains in the earlier internal ZIP.

## What changed

The same 22 target months in eight divisions are evaluated at one, two and three months. Weather added modest value to the one-month ridge benchmark. The advantage depended on predictor timing and the comparison model. At three months, using tuned NB2 with admissions per million as predictors gave lower WIS with weather than without it. That weather model still overestimated total admissions by 119.7%. The evaluation period was already examined. The new comparisons are exploratory.

- [Table-level scores](tables/scores.csv) contain 28 specifications per lead. [Predictions](tables/predictions.csv) contain 14,784 division forecasts with observed outcomes, points, quantiles and scores. Models ending in `_index` add suitability, humidity and wind. Those ending in `_history` omit weather.
- [Paired changes](tables/contrasts.csv) report model minus base with 2-, 3- and 6-month blocks. The macro score averages division log RMSEs. Monthly wins compare monthly mean squared log errors for the point contrast and monthly mean losses otherwise. [Year](tables/year.csv) and [division](tables/division.csv) files show heterogeneity.
- The [NB2 methods](NB_METHOD.md) cover priors, the analytic Hessian and marginal prediction. `raw` uses log(1 + count), `rate` uses log(1 + admissions per million), and `shifted` scales after adding one admission. The digits give slope precision. `cv` selects precision using realized earlier outcomes. `laplace` integrates over approximate parameter uncertainty. All other count rows use plug-in predictions. The point is the predictive mean.
- Ridge rows labeled `scaled` retain signed errors. Rows labeled `centered` remove the lower empirical median standardized error before rescaling. They have identical points. For these rows precision 0 and census none mark inapplicable count-model fields. [Rank frequencies](tables/ranks.csv) correspond to observation ranks or randomized PIT.
- [NB2 selection](tables/selection.csv) records all 264 decisions with validation dates and scores. [Ridge choices](tables/ridge_choices.csv) report earlier tuning decisions. The original ridge ablations and raw-lag comparisons come from [the first study tables](../path_a_2026_12_29/tables/). The original source files and tables are retained.

## Offline reproduction

Extract the internal archive completely. Start in the directory containing `pyproject.toml`. The tested setup uses Windows, CPython 3.13.15 and the installed Times New Roman and Arial families. Install the pinned environment once if needed. Different font versions may change PDF bytes. The statistical analysis does not require fonts.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = (Resolve-Path -LiteralPath 'src').Path
$First = 'research/path_a_2026_12_29'
$Round = 'research/path_a_round2_2026_12_29'
$env:MYPYPATH = $env:PYTHONPATH + ';' + (Resolve-Path -LiteralPath $First).Path + ';' + (Resolve-Path -LiteralPath 'research/paper_2026_12_28').Path
.\.venv\Scripts\python "$Round/verify_round2.py"
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider tests research/review_2026_12_28/test_comparison.py $Round
.\.venv\Scripts\python -m ruff check $Round
.\.venv\Scripts\python -m ruff format --check $Round
.\.venv\Scripts\python -m mypy $Round
```

The verifier reproduces the 144 archived score rows from the supplied excerpt and checks archive hashes when present, the earlier input manifests and the frozen monthly panel. It rebuilds the 12 first-round and eight second-round CSV files and both manifests in temporary folders, then checks six figure files, two generated texts and both PDFs byte for byte. It uses the local prepared weather and population inputs. Earlier paper layouts are excluded from the internal archive. Only the full workspace includes those historical rendering fixtures and supports adding `research/paper_2026_12_28` and `$First` to the pytest paths.

For an editable working copy, preserve a separate copy of the original release for checksum verification. The commands below overwrite generated outputs. The first three reconstruct the inherited inputs from prepared local data. They may be skipped when those inputs still match. [ERA5 acquisition](../path_a_2026_12_29/inputs/era5/provenance.md) is separate and only needed to replace prepared weather tables.

```powershell
.\.venv\Scripts\python research/review_2026_12_28/comparison.py
.\.venv\Scripts\python research/paper_2026_12_28/build.py
.\.venv\Scripts\python "$First/build_revision.py"
.\.venv\Scripts\python "$Round/extension.py"
.\.venv\Scripts\python "$Round/paper.py"
.\.venv\Scripts\python "$Round/plots.py"
.\.venv\Scripts\python "$Round/press.py"
```

To check the forecast comparison alone, run `.\.venv\Scripts\python "$Round/overlap.py"`. To compare the excerpt directly with [the upstream release](SOURCES.md), pass `--source` followed by the path to the original v2.0.1 ZIP. This optional check reads three CSV files in place. It does not execute upstream code. Adding `--build` rewrites the scores and, when the original ZIP is provided, the excerpt. Do this before running `extension.py` because the manifest covers the three evidence CSV files.

Edit [the journal template](template.md), [the workshop template](workshop.md) and [references](references.txt) for durable text changes. The numerical manifest includes those files and the scripts. Run the second-round steps after changing them. Review every numerical statement and page break when results or wording change. The automated tests check selected claims, table inputs, citations, chronology and numerical behavior.

## Submission status

The journal template contains four author placeholders. No ethics, funding, affiliation, contribution or conflict declarations were supplied. Nothing has been submitted. The internal archive includes third-party data. No explicit redistribution grant was found for reference 24. See [source terms and links](SOURCES.md) before making a public release.

The [AI4DPH 2027 call](https://dphconf.org/calls-for-papers-and-prizes-2/workshops-cfp-2/workshop-cfp-artificial-intelligence-and-advanced-computational-methods-for-digital-public-health-ai4dph/) lists 6 January 2027 as the extended deadline. The two-page abstract uses one table, eleven references, 12-point Times New Roman and justified body text. It contains fewer than 1,000 words excluding references. Use the Aims paragraph in the EasyChair abstract field if submitting. Confirm author approval and any overlap with journal submissions before upload. The journal and workshop texts report the same study.
