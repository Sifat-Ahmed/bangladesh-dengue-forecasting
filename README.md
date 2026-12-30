# Dhaka Dengue — v0.6.1 consolidation

**Reviewed manuscript, 30 December 2026** · [Current paper](research/path_a_round2_2026_12_29/manuscript.pdf) · [Research comparison](research/path_a_round2_2026_12_29/LITERATURE.md) · [Search records](research/path_a_round2_2026_12_29/evidence/screen.csv) · [Internal review archive](research/Bangladesh_dengue_reviewed_internal_2026-12-30.zip)

The current second-round files reflect the expanded literature search. Table 7 rescores an earlier eight-division forecast release on overlapping months. The 29 December archives remain frozen. The 30 December revision clarifies lag timing, balances the summaries and adds the Brazilian comparison. The package and its original estimates are unchanged.

**Second-round applied paper, 29 December 2026** · [Journal draft](research/path_a_round2_2026_12_29/manuscript.pdf) · [Anonymous AI4DPH abstract](research/path_a_round2_2026_12_29/AI4DPH.pdf) · [Response to the second report](research/path_a_round2_2026_12_29/RESPONSE.md) · [Rebuild and verification](research/path_a_round2_2026_12_29/README.md)

The second-round revision retains the original comparisons, adds count-model and calibration sensitivities, and documents the source licences. The internal ZIP includes data with unresolved redistribution terms. No submission has been made.

**First-round applied paper, 29 December 2026** · [Revised manuscript](research/path_a_2026_12_29/manuscript.pdf) · [Evidence and rebuild instructions](research/path_a_2026_12_29/README.md) · [Response to the referee](research/path_a_2026_12_29/RESPONSE.md)

Use the second-round draft for the three-horizon applied study. The September manuscript, earlier review and 28 December one-month analysis remain historical records. The sections below describe the v0.6.1 reconstruction.

This release replaces missing experiment implementations with a regenerable **reconstruction**. It does not recover the unavailable original fitting code. The archived numerical claims differ from the new fits and must not be presented as reproduced findings.

The Bayesian v0.7 model and intervention counterfactuals remain deferred. Read [the consolidation report](research/consolidation_v0_6_1.md) and [the corrected serotype audit](research/serotype_audit_v0_6_1.md) before interpreting results.

## Reproduce

Tested with Python **3.13.15** on Windows. From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip install --no-deps --no-build-isolation -e .
.\.venv\Scripts\python -m dengue.pipeline --fetch
```

The last command regenerates every CSV and PNG in `results/`, plus gate JSONs and the input/code/output hash manifest. It downloads only missing files from the pinned public commit; otherwise it runs offline. Input hashes are checked against `config/input_hashes.json`. Hash mismatch or invalid source schema stops the run. `--output results_check` writes an independent reproduction directory. Existing output names are overwritten; use a separate output directory to retain a run.

`requirements.txt` pins runtime and build dependencies; `requirements-dev.txt` pins the validation environment. No credentials are needed. Direct NASA responses now reproduce the four climate inputs at the audited city points; division-wide representativeness and admission provenance remain unresolved. Successful execution alone is not publication-grade source validation.

## What is implemented

- `src/dengue/data.py`: pinned source retrieval, eight-division validation, daily precipitation checks and monthly accumulation.
- `src/dengue/fitting.py`: standardized ridge regression, division effects, two Fourier harmonics, recent-state and climate features, recursive evaluation, and explicit switch scenarios.
- `src/dengue/experiments.py`: v0.4/v0.5/v0.6 reconstructions, fold-wise CV, paired panel switch comparisons, and kernel sensitivity.
- `src/dengue/earlier.py`: reconstructed national benchmarks and fixed-seed synthetic recovery.
- `src/thermal.py` and `src/climate_mechanism.py`: survival-aware relative thermal R0 and monthly rainfall habitat.
- `src/dengue/reporting.py`: regenerated figures, archive comparisons, provenance and scientific gate status.

Original outputs and validation logs are preserved in `archive/v0_6/`. Existing historical research notes are labelled superseded. CSV schemas changed to long-form predictions/folds with explicit model and scenario columns; consumers must migrate. The old panel script now invokes the full reconstruction.

## Validation

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m mypy
.\.venv\Scripts\python -m ruff check src/dengue src/thermal.py src/climate_mechanism.py src/serotype_switch_benchmark_v0_6.py scripts/reproduce_panel_gate_v0_4.py tests/test_consolidation.py
.\.venv\Scripts\python -m ruff format --check src/dengue src/thermal.py src/climate_mechanism.py src/serotype_switch_benchmark_v0_6.py scripts/reproduce_panel_gate_v0_4.py tests/test_consolidation.py
.\.venv\Scripts\python tests/smoke_test.py
.\.venv\Scripts\python tests/validate_case_series.py
.\.venv\Scripts\python tests/synthetic_recovery_test.py
```

Type checking covers the new package and corrected kernels. Historical standalone scaffolds are not comprehensively typed. No Git repository or remote was provided, so there is no branch, commit or PR for this local delivery.

## Primary climate audit update

The subsequent audit downloaded NASA POWER directly for eight city points over January 2018–October 2025. All four model inputs match the provisional daily files exactly over 1,645 overlapping days per division. The remaining climate limitation is spatial representativeness, rather than inability to reproduce the values from NASA. See [paper materials and readiness](PAPER_READINESS.md). Run `python -m dengue.source_verification` to reproduce the saved-source comparison and admissions reconciliation. Earlier division admissions are still missing.

## Admissions audit follow-up

The pinned upstream daily panel has complete dates and aggregates exactly to all 368 current division-month counts. However, 29 of 46 monthly national sums disagree with the separate national series. WHO corroborates the July 2023 national total, and a government-hosted strategy corroborates the 2022 annual total. The cause of the discrepancies remains unresolved. Earlier DGHS report retrieval timed out, so no earlier admission data were added. See [the admission audit](research/admissions_audit/REPORT.md). Reproduce with `python -m dengue.admissions_audit`.

## Exploratory manuscript

Read the [manuscript](manuscript/manuscript.md), [fold-level supplement](manuscript/supplement.md), and [submission gaps](manuscript/SUBMISSION_CHECKLIST.md). Regenerate manuscript tables and figures without refitting using `.\.venv\Scripts\python manuscript/build_manuscript.py`. Numerical checks, source hashes and a headline claim ledger accompany the draft. Author declarations and source issues remain unresolved; this is not a submission-ready or prospectively validated study.
