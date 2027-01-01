# Changelog

## 1.3.0 — Simple forecasting baselines & editorial pre-submission hardening — 2027-01-01

- Added `research/path_a_round2_2026_12_29/baselines.py` and `test_baselines.py` evaluating strictly origin-available persistence, seasonal-naïve, expanding log-scale monthly climatology, and expanding count-scale monthly climatology baselines on the exact same 2024–2025 development (22 months) and 2026 retrospective (11 months) targets, horizons (1–3 months), point metrics, and median-centered empirical residual WIS distributions.
- Generated hash-locked `r2_simple_baselines.csv` and `r2_simple_baselines_paired.csv` (paired 3-month block contrasts), expanding total verified outputs to 37 CSVs across 106 passing tests.
- Aligned `README.md` and `CITATION.cff` with standardized model terminology (`history-only`, `suitability-assisted`, `auxiliary-weather`, `conventional-weather`) and complete co-author metadata.

## Third-round verification hardening & sensitivity diagnostics — 2026-12-31

- Tightened `assert_csv_close()` in `scripts/reproduce_all.py` to enforce exact equality on key/count/observation columns and `1e-4` tolerances on continuous scores and log-scale contrasts, while scoping looser tolerances strictly to count-scale admission rows and discrete integer quantiles (closes `#14`).
- Tightened `_assert_nb2_parity()` in `extension.py` so every rebuilt discrete NB2 quantile must match `nbinom.ppf` of its own fitted `(mu, size)` and verified 1-count boundary steps require `abs(CDF - level) <= 1e-4`.
- Extended `diagnostics_r2.py` with `r2_centering_all_leads.csv` (all 6 period × lead cells + 2026 sub-windows), `r2_residual_windows_2026.csv` (10 residual window lengths, 6–24 months), and `r2_resampling_sensitivity.csv` (circular vs. non-wrapping block shifts, exact 6,561/14,641-draw WIS enumeration, and live-vs-prior-year weather contrasts), bringing total verified outputs to 35 CSVs.

## Second-round reproducibility & calibration diagnostics — 2026-12-31

- Fixed `holdout/prepare_holdout.py` to match the pinned Mendeley V1 daily schema (`cum_admitted`, `new_total_24h`, `includes_dhaka_city`, `printed_cum_admitted`, `region`, and Open-Meteo ERA5 headers) with atomic scratch-directory writes and end-to-end schema integration tests in `test_prepare_holdout.py` (closes `#10`). Rebuilt monthly admissions and ERA5 panels reproduce all three committed holdout CSVs byte-for-byte.
- Added `_assert_nb2_parity()` in `extension.py` and a Chattogram August 2024 boundary regression test in `test_round2.py` to keep continuous point/dispersion/actual checks strict while logging keys, fitted parameters, and neighboring CDF values for verified 1-count discrete NB2 quantile boundary steps (closes `#12`).
- Extended `diagnostics_r2.py` with 1-month 2026 WIS component decomposition (`r2_wis_components_2026.csv`) and leave-one-month/leave-one-division calibration sensitivity checks (`r2_calibration_sensitivity_2026.csv`).
- Updated `scripts/reproduce_all.py`, `verify_round2.py`, and `README.md` to report exact dynamic manifest CSV counts (`32 CSVs`), enforce strict non-quantile tolerances in `assert_csv_close()`, and qualify the 2026 weather exceptions accurately.

## Public reproducibility release & 2026 holdout — 2026-12-30

- Integrated the frozen-model out-of-sample evaluation for November 2025–November 2026 (primary window January–November 2026: 88 division-months, 181,620 admissions; September–November 2026 surge: 145,774 admissions) as Table 8 and Figure 4 in the full journal manuscript (`manuscript.pdf`, 27 pages), while keeping all 2024–2025 tables and the 2-page workshop abstract byte-for-byte unchanged.
- Added `holdout_2026.py`, hash-locked offline holdout inputs (`holdout/hashes.json`), `holdout_manifest.json`, and regression tests (`test_holdout_2026.py`), and extended `verify_round2.py` to rebuild and verify all 25 CSVs, three manifests, and eight figures.
- Configured `uv` (`pyproject.toml` dependency groups, `.python-version`, `uv.lock`), byte-preserving `.gitattributes`, dual MIT/CC BY 4.0 `LICENSE`, `CITATION.cff`, typed end-to-end runner `scripts/reproduce_all.py` with tests, and GitHub Actions CI.

## Manuscript review — 2026-12-30

- Defined the origin-based weather lags for the archived comparisons and reported the one-month results for all three sources and model families. The numerical tables are unchanged.
- Added Roster et al., identified version 2 of the Nath preprint and recorded the [publication checks](research/path_a_round2_2026_12_29/LITERATURE.md).
- Moved the workshop comparison to Results and applied left-aligned references in the current renderer. Added regression checks for the text, archived scores and PDF spacing.

## Literature review and prior forecasts — 2026-12-29

- Documented [the targeted search and source checks](research/path_a_round2_2026_12_29/LITERATURE.md) and revised the journal and workshop comparisons. Replaced a preprint with its journal citation and linked corrections.
- Rescored 12,672 archived forecasts on 176 matched division-months per lead, using both series of reported counts. Added Table 7, attribution, offline verification and citation tests.
- Preserved the earlier internal archives, model fits and original numerical tables. The revised review bundle remains internal.

## Second-round applied paper — 2026-12-29

- Added [matched count forecasts and centered residual comparisons](research/path_a_round2_2026_12_29/README.md) with origin-specific penalty selection, Laplace uncertainty, paired ranges and checks for identical point forecasts.
- Revised the journal and anonymous workshop drafts. Added [the response](research/path_a_round2_2026_12_29/RESPONSE.md), model derivation, source terms and an offline verifier covering both rounds.
- Kept the first-round research files, package, dependencies and original results unchanged.

## Applied paper revision — 2026-12-29

- Added an isolated [three-horizon study](research/path_a_2026_12_29/README.md) with rolling tuning, weather ablations, ERA5 comparisons, dated census offsets and conditional hierarchical negative binomial forecasts.
- Added observation timing scenarios, retransformation checks, weighted interval scores, rank diagnostics, paired within-year resampling, revised figures and the [referee response](research/path_a_2026_12_29/RESPONSE.md).
- Added the three existing PDF dependency pins to the development environment. Kept the package API, original results and historical drafts unchanged.

## Research review — 2026-12-28

- Added a [dated review package](research/paper_2026_12_28/README.md) with a monthly evaluation against persistence, seasonal persistence and admission history across eight divisions.
- Reconstructed the July 2024 reporting boundary, compared sources, weather timing and annual label scenarios, and reported paired differences across months.
- Added the revised manuscript, figures, anonymous AI4DPH abstract and author checklist. Kept the v0.6.1 package interface, input locks, earlier results and September manuscript unchanged.

## 0.6.1 — 2026-09-09

- Added installable package and one-command reconstruction of all result tables/figures, pinned dependencies and verified input hashes.
- Preserved original results in an archive and exposed differences from reconstructed fits.
- Corrected monthly rainfall units/baseline and survival-aware thermal kernel; added leakage, boundary, unit and identifiability tests.
- Added fixed-spec panel switch comparisons, fold spreads, paired differences and 2025 sensitivity scenarios.
- Corrected two 2025 publication-year/2023 sampling-year errors; nationwide 2025 serotype status remains unresolved.
- Updated README and methods. Deferred v0.7 and intervention gates.
- CSV schemas now use long-form model/fold/scenario rows. `dominant_serotype(2025)` and switches involving 2025 require an explicit assumption.

### Primary-source audit follow-up

- Added an offline-reproducible NASA POWER audit and eight saved primary series (2018–October 2025). All 52,640 overlapping input values match exactly.
- Added missing-value/unit/date validation and enforced primary-response hashes.
- Added monthly and annual panel/national admission reconciliation and PAPER_READINESS.md. Earlier division cases remain unverified.

### Admissions audit follow-up

- Added a hash-checked upstream daily admission audit with strict completeness and count validation.
- Reproduced all 368 monthly totals from 11,200 daily records; documented 29 discrepant national months and source-check priorities.
- Archived government/WHO corroboration and a visual check of the 2022 annual anchor.
- Saved an unsent source-data request; no earlier outcomes merged because original bulletin access failed.
- Validation: 22 tests pass; mypy passes 11 source files; audit lint/format pass.
