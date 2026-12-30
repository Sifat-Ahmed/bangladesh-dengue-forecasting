# Evidence and reproducibility notes · 28 December 2026

[Decision note](REVIEW.md) · [Individual bulletin checks](bulletin_index.csv) · [National months](national_check.csv) · [Division months](division_check.csv) · [Disputed days](daily_differences.csv)

## Inputs and access

The local study uses reported hospital admissions, classified by reporting location. These figures cannot establish residence, individual infection counts or severity. The new exercise tests sensitivity to source and aggregation choices on previously examined dates. It does not estimate a biological effect.

- Original admissions and weather come from the [pinned GitHub revision](https://github.com/prottoy94/Machine_Learning_Project/tree/fdab7e07f8d6c2bf8c1af03f3c3789db4343d161). The [September audit](../admissions_audit/REPORT.md) verified its internal aggregation. The [NASA POWER comparison](../source_audit/) covers 52,640 overlapping values at eight city points. That check does not establish division-wide weather means. Climate inputs are identical across this review’s paired comparisons.
- Saha D and Sahajee Prachi P (2026), [Daily District-Level Dengue Hospitalisations, Deaths and ERA5 Weather in Bangladesh, 2022–2026](https://doi.org/10.17632/xmkrm5mpjt.1), Mendeley Data V1, 10 December, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They credit Naher N (2026), [An Empirical Study of Dengue Outbreaks in Bangladesh Using Visibility Graph and Feature-Ranking Analysis](https://doi.org/10.17632/z5mvwrfgsz.1), V1. Both appear in the draft references. This review uses Saha and Sahajee Prachi’s aggregate extraction and source metadata. The authors give 1,760 recovered reports and 38 missing dates over their complete period. These counts describe their release, which extends beyond the subset used here.
- [Source registry](inputs/sources.json) records download locations, original SHA-256 digests verified against publisher metadata, cutoff dates and hashes of the included subsets. Changes are date filtering and newline normalization. The new division data stop on 31 October 2025. The national and release metadata files stop on 31 August 2026. The source downloads contained subsequent dates. No September–December 2026 outcomes entered fitting or scoring. The public 27 December total was checked separately. Do not assume a blind 2026 evaluation after viewing these data.
- The [DGHS archive](https://dghs.gov.bd/pages/static-pages/dengue-press-release-gxrgtg-6a9eb4cc7a024513d1b8c896) lists the historic bulletins. Several dashboard links returned HTTP 403. The [index](bulletin_index.csv) records the original and archived URL, hash and page locators for every PDF retrieved via the release manifest. The 60 files matched the manifest. The 56 month-end totals also appeared in the text layer of the specified PDF pages after normalizing Bengali digits and thousands separators. This targeted check leaves individual table rows unaudited except where specified. Source PDFs may contain additional sensitive information and are excluded from this review folder. Recheck with the recorded links and hashes. Do not redistribute entire reports without assessing permissions and privacy.

## Source checks

| Comparison | Outcome |
|---|---|
| Original daily vs original monthly | 11,200 records sum to 368/368 original division-month counts. |
| New vs original daily counts | 11,104 comparable division-days. 10,894 match and 210 differ. Twelve dates lack observations for all eight divisions. |
| Complete daily sums | 328 division-months have full daily coverage. 258 match the original panel and 70 differ. Incomplete months remain blank in this comparison. |
| Differences of cumulative division totals | 352 computable division-months. 253 match the original and 99 differ. The July 2024 summary lacks cumulative division counts. That affects July and August for every division, leaving 16 blanks. |
| Differences of printed national totals | 54/56 match the national file from January 2022 through August 2026. This includes 46/46 in the original panel interval and 8/8 in January–August 2026. Only November and December 2025 differ. |

New daily data contain two Dhaka rows. Include the one covering city hospitals and omit the overlapping row that excludes them. A daily reporting window ends at 08:00 per the release documentation. Monthly changes in year-to-date counts can include late corrections. They are distinct from sums of daily admissions. No gap was imputed, no division was scaled to a national total, and no disagreement was resolved by choosing a better model score.

**Targeted verification.** The four largest absolute daily differences were selected deliberately. Their agreement with the second extraction does not estimate an overall error rate. Page numbers refer to the archived files in [the index](bulletin_index.csv).

| Date and division | Original | Second extraction | DGHS check |
|---|---:|---:|---|
| 28 Jul 2023 · Chattogram | 390 | 61 | [p. 4](https://web.archive.org/web/20261012095220id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20230728_dengue_all.pdf#page=4) shows 26 government and 35 private admissions. |
| 27 Sep 2022 · Dhaka | 35 | 335 | [pp. 1, 4](https://web.archive.org/web/20261012095624id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20220927_dengue_all.pdf) give 320 city and 15 outside. |
| 4 Jul 2023 · Dhaka | 192 | 491 | [pp. 1, 4](https://web.archive.org/web/20261012095240id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20230704_dengue_all.pdf) give 429 city and 62 outside. |
| 11 Oct 2022 · Dhaka | 231 | 484 | [pp. 1, 4](https://web.archive.org/web/20261012095612id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20221011_dengue_all.pdf) give 462 city and 22 outside. |

**Reporting dates matter.** [31 October 2025](https://web.archive.org/web/20261012094121id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20251031_dengue_all.pdf), [30 November](https://web.archive.org/web/20261012094057id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20251130_dengue_all.pdf) and [31 December](https://web.archive.org/web/20261012094034id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20251231_dengue_all.pdf) report cumulative admissions of 69,862, 94,402 and 102,861. Differences give 24,540 and 8,459. The national file uses 24,530 and a residual 8,469. The November chart on p. 4 labels November 24,530. The December chart on p. 4 shows 24,535 for November, 8,464 for December and six observations in an unlabeled category. Use the reporting date and definition in any revision. Do not infer an allocation for the six. For deaths, the year-end press release header gives 413 while the extraction's national table gives 412. No death variable entered the model.

## What was tested

The [offline comparison](comparison.py) calls the existing v0.6.1 loaders, fitting, prediction and scoring functions. It fits all six families once per condition, switch setting and division. The original counts, sums of the newly extracted district totals, and the printed-subtotal variant give three conditions, with 144 paired records. Cases change together in training, initialization and scoring. All model inputs for the new comparison are restricted to January 2022 through December 2023. The first six months initialize history. Each fit uses seven divisions with a common ridge penalty of 10 and lags of 1, 1, 1 and 2 months for temperature, rainfall, humidity and wind. Within 2023 the withheld division's predictions are fed back recursively. All other divisions contribute their 2023 outcomes. The folds share a national shock and training data. Standard deviations describe between-fold spread.

Before replacing any subtotals, 61 of 192 original division-month values differ. The only two discrepant cumulative division subtotals that affect this interval are in Rajshahi. On [31 July 2023](https://web.archive.org/web/20261012095219id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20230731_dengue_all.pdf#page=5) the row sum is 1,065 and the printed subtotal is 1,056 (p. 5). On [31 August](https://web.archive.org/web/20261012095153id_/https://dashboard.dghs.gov.bd/osource/images/docs/vpr/20230831_dengue_all.pdf#page=9) the row sum is 4,172 and the printed subtotal is 4,163 (p. 9). Both discrepancies appear in the source quality checks. Their effect on monthly national sums is +9 in July, zero in August and −9 in September. The printed-subtotal variant restores exact agreement in all 24 months. The separate row-sum comparison preserves the original extraction. These are two versions of the same source.

## Reproduce the comparison

From the project root, use the existing pinned environment. These commands require no network access after installation.

```powershell
.\.venv\Scripts\python research/review_2026_12_28/comparison.py
.\.venv\Scripts\python -m pytest -p no:cacheprovider -q tests research/review_2026_12_28/test_comparison.py
```

The first command regenerates national_check.csv, division_check.csv, daily_differences.csv, paired_folds.csv and summary.csv in this folder. The second verifies the original package and the new source comparisons, including the 48 previously saved paired fold differences. The bulletin index records a separate retrieval and document inspection. The draft and research note are static documents.

## Other datasets screened

- [Pulok, DengueScope v1.1.0](https://doi.org/10.5281/zenodo.25323822), 17 December 2026. Its data archive provides a second transcription of 31 December releases matching the four annual admission totals for 2022–25. Both sources ultimately rely on DGHS. Its historical coverage note records 123 daily releases in 2019 and 30 in 2020. This does not supply a complete earlier panel.
- [Rahman and Mohammed, v2.0.1](https://doi.org/10.5281/zenodo.25581820), 23 December 2026, includes monthly national counts and a division table derived from [Hasan et al.](https://doi.org/10.17632/cgwjshkx5k.2). The latter describes confirmed infections and is dated 11 December 2025 despite nominal coverage through December. Annual division sums in the derivative are 65,081 in 2022 and 323,971 in 2023 compared with 62,382 and 321,179 DGHS admissions. Treat 2020–21 as a lead pending endpoint and source verification. Do not splice these into the admissions panel.

The original manuscript, frozen results and model code have separate hash manifests. The dated review leaves them intact. The new extraction and these checks improve traceability. They do not establish independent surveillance, future performance, representative sampling or a right to publish all upstream files.
