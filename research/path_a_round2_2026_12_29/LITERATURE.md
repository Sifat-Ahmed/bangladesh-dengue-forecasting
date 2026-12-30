# What earlier research changes about this paper

**29 December 2026 UTC · Targeted literature review for the Bangladesh admission study**

[Journal draft](manuscript.pdf) · Publication follow-up on 30 December below · [Search records](evidence/screen.csv) · [Matched scores](evidence/matched_scores.csv) · [International comparisons](PRIOR_INTERNATIONAL.md) · [Reference list](references.txt)

## What can the paper claim?

Earlier studies already forecast dengue at multiple leads in Bangladesh, compare climate with admission history, use serotype information and check interval coverage. A public release even contains forecasts for the same eight divisions and target months. Priority claims about these features would be unsafe.

The paper now asks **when an apparent benefit from weather survives a change in data availability, the error measure or interval calibration**. It looks at equal-weight division errors and errors measured in admissions, and at the influence of 2023 forecast errors on later intervals. Its contribution is a retrospective comparison. The simulated delays do not document the real release schedule. The year indicator cannot identify a serotype effect. A future test would need dated releases and new seasons.

## Closest Bangladesh comparisons

Journal citation numbers below follow the revised paper. The compact workshop bibliography has its own numbering.

| Source and evidence examined | What it established | How it changes our interpretation |
|---|---|---|
| [Fuad, Milki and Aziz, PLOS One, 2026](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0353069), ref. 13. Methods, Tables 6 and 8, discussion and [companion code](https://doi.org/10.5281/zenodo.19589534) metadata | Forecasts for 11 districts over one to six months. They varied climate and serotype inputs and compared common targets. The temporal fusion transformer’s 80% intervals covered none of the outbreak observations. | Cite on pp. 3 and 19. Their annual serotype shares differ from our calendar indicator. They documented undercoverage during outbreaks. We examine how past errors can inflate intervals after an outbreak. |
| [Khondaker and Kamrujjaman, Royal Society Open Science, 2026](https://doi.org/10.1098/rsos.260746), ref. 10. [Publisher abstract and record](https://api.crossref.org/works/10.1098/rsos.260746) | Same January 2022–October 2025 span in Dhaka and Barishal. They added the previous month’s cases to weather predictors. | We add weather to a history and seasonality benchmark. The journal article replaces the arXiv version. The comparison order matters. |
| [Shafin, Research Square preprint, v1](https://doi.org/10.21203/rs.3.rs-9022720/v1), ref. 11. Abstract | Under rolling evaluation on a national monthly series, lagged climate did not yield a statistically significant improvement beyond recent counts and seasonality. | This is a close precedent for the question itself. The division analysis gives smaller divisions equal weight. We cannot attribute differences solely to aggregation. |
| [Islam and colleagues, BMC Public Health, 2026](https://link.springer.com/article/10.1186/s12889-026-30602-7), ref. 12. Accepted article abstract, methods and results summary | The 32-week holdout RMSE was 503.5 cases with weather, 416.2 for the autoregressive model and 333.5 for seasonal ARIMA. | Weekly results can favor simpler models. We compare directions of change because time units, scales and denominators differ. |
| [Rahman and Mohammed, Zenodo, v2.0.1](https://doi.org/10.5281/zenodo.25581820), ref. 15. Data, documentation, code inspected as text and forecast files | This December 2026 release includes rolling one- to three-month forecasts for eight divisions, multiple climate products and interval scores. | The direct overlap warrants reanalysis. See pp. 8, 17 and 19. Cite as a dataset and code release. No journal review is implied. |

### Direct comparison on common dates

We extracted [12,672 archived forecasts](evidence/archived_points.csv) for January 2024 through October 2025. At each of three leads we matched 176 division-months for ridge, random forest and XGBoost. There are eight configurations across two analysis stages, including two history entries. Each weather model is compared with the history fit from its own stage. [The script](overlap.py) checks the ZIP version, outcomes, forecast origins and target alignment. Source data, licences and changes are documented in [the attribution note](SOURCES.md).

Here are one-month ridge changes, weather minus history, for the ERA5 capital series in stage S10. Negative differences favor weather. Log RMSE is computed separately by division on log(1 + admissions) and averaged across divisions. Count MAE is the mean absolute error in admissions across all 176 observations.

| Evaluation counts | Change in mean division log RMSE | Change in count MAE |
|---|---:|---:|
| [Hasan, Ifti and Ifty, Mendeley Data v2](https://doi.org/10.17632/cgwjshkx5k.2), as distributed with the archived forecasts | +0.02798 | −122.44 |
| [Our reconstruction](../path_a_2026_12_29/tables/points.csv) | +0.02771 | −122.65 |

The reversal survives both outcome definitions. It is specific to the model and weather input. The panel weather variables and area-averaged MERRA-2 both reduced one-month ridge log RMSE on the archived counts. Table 7 reports three sources for each model. [All 144 scores](evidence/matched_scores.csv) include both outcome series, reference fits and longer rain lags.

The two series disagree in 47 of 176 division-months. Their totals differ by only 43 admissions (171,119 versus 171,076), but absolute differences sum to 2,929. Large national discrepancies offset one another in October and November 2024. We retain both series. No amount of rescoring can establish the causes of those discrepancies.

We did not retrain the released models or execute third-party code. The different training histories, predictor sets and weather products preclude ranking the two projects by their raw errors. Overlapping targets offer no independent test season. The comparison was added after the original results were known.

## Other work examined

- **Earlier local and national studies.** References 3–9 cover lagged climate, temperature variation, annual predictions, climatic suitability, comparisons across five divisions, data disaggregation and a one-week nationwide admission study. [Haque et al.](https://doi.org/10.1186/s12889-026-30204-3) provide a useful comparison for the role of recent admissions. [Hossain et al., medRxiv](https://doi.org/10.1101/2025.09.14.25335716), ref. 14, already use probabilistic scoring. The latter comparison is based on the [preprint abstract](https://api.medrxiv.org/details/medrxiv/10.1101/2025.09.14.25335716).
- **Adjacent Bangladesh designs.** The screened abstracts cover [weather feature selection](https://doi.org/10.1038/s41598-024-83770-0), [time resolution and downscaling](https://doi.org/10.1186/s12879-025-11159-z), [monthly trends and meteorological associations in 2008–2024](https://doi.org/10.1371/journal.pone.0323238), [daily Dhaka models evaluated in 2024](https://doi.org/10.1186/s12879-026-13573-3), [national statistical and machine learning models](https://doi.org/10.1002/hsr2.72207) and [district warning models with wider social and environmental predictors](https://doi.org/10.3390/tropicalmed11030073). They inform the choice of comparators. We did not pool scores across these designs.
- **Recent preprints and software.** [EpiST-Former](https://doi.org/10.21203/rs.3.rs-11653970/v1) describes seven-day admissions prediction in eleven districts with a persistence benchmark. [EpiST-Shield](https://doi.org/10.5281/zenodo.23572710) describes 64-district rolling forecasts with conformal intervals. [Sayem et al.](https://doi.org/10.5281/zenodo.24439424) release code for district forecasts using cross-border environmental context. These descriptions come from the preprint abstract and repository records. We did not independently validate the results.
- **Serotype evidence.** National surveillance, a Chattogram sample and a [two-hospital genomic preprint](https://doi.org/10.64898/2026.12.24.26371404) have different sampling frames. The latter [abstract](https://api.medrxiv.org/details/medrxiv/10.64898/2026.12.24.26371404) reports a rise in DENV-3 through 2025. A single national label inferred from these clinical cohorts would overstate the evidence. References 20–21 and 39–41 support the distinction on p. 8.
- **International evidence.** The [international study matrix](PRIOR_INTERNATIONAL.md) separates weather added to recent cases from improvements over seasonal averages. References 17–19 and 42–48 place the Bangladesh results in the context of established methods, variable weather benefits, shared forecast targets and prospective evaluation.

## Publication and results check, 30 December 2026 UTC

This follow-up covers the named studies. The original four-database search and its 182-record count remain dated 29 December. We checked titles and authors, Crossref and OpenAlex matches, medRxiv version histories and DataCite relations. New journal records can appear under different titles or before indexing.

| Work | Evidence checked and decision |
|---|---|
| [Roster, Connaughton and Rodrigues, 2022](https://academic.oup.com/aje/article/191/10/1803/6588223) | Methods, Tables 3–4 and Figure 1. Added as ref. 42 on p. 19. Among models compared across 234 Brazilian municipalities, a random forest with dengue history alone performed best overall in one-month validation. Local choices varied. This result does not imply a uniform disadvantage from weather in every city. |
| [Shafin](https://api.crossref.org/works/10.21203/rs.3.rs-9022720/v1) and [Hossain et al.](https://api.medrxiv.org/details/medrxiv/10.1101/2025.09.14.25335716) | No corresponding journal record identified. References 11 and 14 retain their preprint labels. |
| [Nath et al., v2](https://www.medrxiv.org/content/10.64898/2026.12.24.26371404v2) | [Version history](https://api.medrxiv.org/details/medrxiv/10.64898/2026.12.24.26371404) lists v1 on 25 December and v2 on 27 December. Reference 41 now identifies v2. The two-hospital finding on p. 8 still applies. |
| [Rahman and Mohammed v2.0.1](https://doi.org/10.5281/zenodo.25581820) | The deposit README names a manuscript, *Leakage-Free Forecasting of Monthly Dengue Hospital Admissions in Bangladesh*, and describes it as unpublished. The [version metadata](https://api.datacite.org/dois/10.5281/zenodo.25581820) and [concept record](https://api.datacite.org/dois/10.5281/zenodo.24486544) link the deposited versions. Searches by article title in Crossref, OpenAlex, Europe PMC and DataCite, plus author and web searches, yielded no matching public preprint or journal paper. Cite the release as ref. 15 and repeat this check before submission. |
| [EpiST-Former](https://api.crossref.org/works/10.21203/rs.3.rs-11653970/v1), [EpiST-Shield](https://api.datacite.org/dois/10.5281/zenodo.23572711) and [Sayem et al.](https://api.datacite.org/dois/10.5281/zenodo.24439425) | The located records describe a preprint, software and a data release, respectively. We found no matching journal versions. Keep the three entries in the adjacent-work notes. |

### Timing and direction of effects in Table 7

In the archived code, `dengue_rerun.py` passes the forecast origin to `pfeat`, and `extensions_s15.py` passes it to `pf`. Each uses weather indexed backwards from that month. At lead h for target t, the three months in Table 7 are T, T − 1 and T − 2, with T = t − h. For a March forecast issued at the end of January, they are January, December and November. This verifies the month indices. No archival check can establish that the final reanalysis values were available on those dates.

One-month changes on archived outcomes from [the matched scores](evidence/matched_scores.csv) appear below. Each cell reports change in mean division log RMSE followed by change in count MAE, in admissions. Negative values favor adding weather. As in Table 7, the original panel and capital ERA5 comparisons come from S10. The area MERRA-2 comparison comes from S15.

| Model | Original panel | ERA5 capitals | MERRA-2 area |
|---|---:|---:|---:|
| Ridge | −0.061 / −61.0 | +0.028 / −122.4 | −0.022 / −102.6 |
| Random forest | −0.006 / +9.7 | −0.001 / +16.5 | +0.006 / +28.9 |
| XGBoost | −0.003 / +11.8 | +0.066 / +28.8 | +0.072 / +75.6 |

All six one-month tree comparisons increased count MAE. XGBoost showed a small reduction in log RMSE with panel weather and increases with ERA5 and MERRA-2. The sign of the random forest log RMSE change for MERRA-2 depended on the outcome series (+0.006 with archived counts and −0.002 with reconstructed counts). The two compilations give the same direction for both errors for all three one-month ridge comparisons.

Table 7 reports log RMSE changes for the archived counts. Its text and the supplement distinguish the second outcome series. The independent pipeline supplies point forecasts for this comparison. Our delay scenarios, interval recalibration and count-model sensitivities remain analyses of our own forecasts. The shared target dates limit claims about performance in new seasons.

## How the search was checked

This was a targeted search through **29 December 2026 UTC**. We looked for direct overlap in data, validation design and question, including findings unfavorable to weather. Titles were screened and selected abstracts, full texts, tables and repositories were checked as indicated above and in the linked audit notes. Broad topic labels in the [record list](evidence/screen.csv) use title keywords to aid navigation. They are not quality ratings or systematic-review exclusion decisions.

| Source | Query and limits | Retained records before merging |
|---|---|---:|
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) | `dengue[Title/Abstract] AND (Bangladesh[Title/Abstract] OR Dhaka[Title/Abstract]) AND (forecast*[Title/Abstract] OR predict*[Title] OR early warning[Title/Abstract] OR time series[Title]) AND ("1900/01/01"[Date - Publication] : "2026/12/29"[Date - Publication])` | 55 |
| [Europe PMC](https://europepmc.org/) | `TITLE_ABS:dengue AND (TITLE_ABS:Bangladesh OR TITLE_ABS:Dhaka) AND (TITLE_ABS:forecast* OR TITLE:predict* OR TITLE_ABS:"early warning" OR TITLE:"time series") AND FIRST_PDATE:[1900-01-01 TO 2026-12-29]` | 64 |
| [Crossref](https://api.crossref.org/works) | `query.title=dengue forecasting Bangladesh`, `until-pub-date:2026-12-29`. First 100 ranked records, keeping titles with dengue and either Bangladesh or Dhaka. | 75 |
| [OpenAlex](https://openalex.org/) | `title.search:dengue AND (Bangladesh OR Dhaka) AND (forecasting OR prediction OR predictive OR early warning),to_publication_date:2026-12-29` with 200 records per page | 88 |

The first three searches yielded 132 records after merging on DOI or PubMed identifier. Adding OpenAlex matched 37 DOIs and one title with [PMID 22885261](https://pubmed.ncbi.nlm.nih.gov/22885261/). The resulting **182 records** include preprints, datasets, editorial material, companion records and multiple versions. A count of distinct studies cannot be inferred. The release concept record for Rahman and Mohammed points to the exact version used in the paper.

Additional searches by title, author, publication identifier and topic covered serotype surveillance, reported admissions, forecasting benchmarks and interval calibration. Those sources are outside the four-query count. We checked Crossref, DataCite, preprint records and source pages, including corrections and journal replacements. [The local evidence audit](AUDIT_LOCAL.md) and [methods audit](AUDIT_METHODS.md) cover all 30 prior references. Use the [numbering crosswalk](REFERENCE_MAP.md) for the current 48 references, including datasets and methods. The two corrections are attached to their original references.

This search has limits. Rankings and index coverage change. Work without searchable English terms, recent unindexed studies and studies describing individual districts without naming Bangladesh or Dhaka may be missed. Some comparisons rely on abstracts or repository metadata. The review supports the distinctions above and cannot establish exhaustive coverage or a first-in-country claim.

Before submission, repeat the searches with a new cutoff and check relevant preprint identifiers for publications or corrections. Compare newly found designs with the discussion even if they report null results. Save the existing ledger before adding new records.
