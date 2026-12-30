# Admissions provenance audit — 2026-09-09

The current panel aggregates its upstream daily data correctly. Its agreement with the underlying DGHS bulletins is **not established**. No epidemiological inputs or fitted results were changed.

## Completed checks

- Retrieved the pinned repository's `Dataset.csv`, saved as `upstream_daily.csv` with a SHA-256 lock.
- Verified 11,200 rows: eight divisions × 1,400 days, January 2022–October 2025.
- Verified unique division-day keys, complete dates and nonnegative integer patient counts.
- Recomputed all 368 division-month sums. Every sum exactly matches `data/raw/panel.csv`.
- Compared national sums: 29 of 46 months disagree with the existing national dataset. These differences therefore predate monthly aggregation; they are not introduced by the v0.6.1 aggregation routine.

Reproduce offline from the project root:

```powershell
.\.venv\Scripts\python -m dengue.admissions_audit
```

## Corroborated anchors

1. The government-hosted **National Dengue Prevention and Control Strategy (2024–2030), December 2023** states 62,382 cases and 281 deaths for 2022 on printed page 3 (PDF page 14). Both the paragraph and chart were visually inspected. The PDF carries a draft watermark; it is corroboration, not a substitute for the original year-end admission bulletin. The local filename `guideline.pdf` is only a download filename; the document is a prevention/control strategy, not the clinical-management guideline.
2. [WHO DON481, 11 August 2023](https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON481) explicitly reports 43,854 cases in July 2023, matching the national dataset and exceeding the panel's 43,633 by 221. WHO describes hospital-based surveillance and distinguishes Dhaka city from Dhaka division excluding the city. This makes explicit geography definitions essential. It does not establish which individual panel observations require correction.

The July discrepancy is localized but not resolved: reporting cutoffs, geographic inclusion, revisions or transcription could explain it. Do not apportion the difference across divisions or rescale observations to force agreement.

## Priority source checks

| Month | Panel | National | Panel minus national |
|---|---:|---:|---:|
| October 2022 | 21,073 | 21,932 | −859 |
| July 2024 | 3,401 | 2,669 | +732 |
| September 2022 | 9,557 | 9,911 | −354 |
| July 2023 | 43,633 | 43,854 | −221 |
| June 2023 | 5,752 | 5,956 | −204 |

The full ordered list is `discrepancy_priorities.csv`. These are audit priorities, not verified corrections.

## Earlier-panel recovery status

The original [DGHS report archive](https://old.dghs.gov.bd/index.php/bd/home/5200-daily-dengue-status-report) is indexed with 2019 and 2020 dates, but direct HTTPS and HTTP retrieval timed out. The current-domain version of the known December 2022 bulletin path returned HTTP 404. No report bytes or earlier division counts were recovered from those attempts.

The [2019–2023 spatial paper](https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0012503) analyzes earlier spatial patterns, but its stated monthly analysis covers 2022/2023, and its availability statement points back to the unavailable DGHS archive. It does not provide a verified earlier monthly panel in the material retrieved here. Annual spatial totals must not be converted into monthly observations.

No 2018–2021 admission values have been fabricated, imputed or merged. Earlier climate is already available, but the monthly outcome extension remains blocked by source access and unresolved provenance. A precise, unsent data request is saved in `DATA_REQUEST_DRAFT.md` for obtaining the necessary records and definitions.

## Saved evidence

- `upstream_daily.csv`: pinned secondary daily source.
- `guideline.pdf`, `guideline_page14.txt`, `guideline_page14.png`: government-hosted strategy and inspected anchor page.
- `who_don481.html`: saved WHO source.
- `plos_2019_2023.html`: saved paper and availability statement.
- `source_registry.csv`: source URLs, retrieval status and evidence limits.
- `daily_panel_reconciliation.csv`, `discrepancy_priorities.csv`, `audit_summary.json`: generated audit outputs.
- `../../config/admissions_audit_hashes.json`: immutable input checks.

Validation: 22 tests pass; mypy passes across 11 source files; new audit lint and formatting pass. The existing code package was extended with a focused audit module. README and CHANGELOG updated; .gitignore unchanged. No Git repository or remote exists, so no commits, push or PR were possible.
