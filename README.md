# Bangladesh Dengue Forecasting Across Three Horizons (2022–2026)

[![CI](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/actions/workflows/ci.yml/badge.svg)](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/Code_License-MIT-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/Data_&_Text-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Reproducible empirical evaluation of weather-assisted and history-only dengue hospital-admission forecasts across Bangladesh's eight administrative divisions at 1-, 2-, and 3-month horizons, covering the **2024–2025 development panel** (`171,076` admissions; `176` division-months per lead) and a **frozen-model 2026 out-of-sample resurgence evaluation** (`181,620` admissions across January–November 2026, including `145,774` during September–November 2026).

## Key Artifacts

- **Full manuscript (27 pages):** [manuscript.pdf](research/path_a_round2_2026_12_29/manuscript.pdf) · [manuscript.md](research/path_a_round2_2026_12_29/manuscript.md)
- **Main figures:**
  - [Figure 1 — Paired log-RMSE contrasts](research/path_a_round2_2026_12_29/figures/paired.png)
  - [Figure 2 — 2024–2025 division trajectories](research/path_a_round2_2026_12_29/figures/trajectories.png)
  - [Figure 3 — Probabilistic calibration & rank histograms](research/path_a_round2_2026_12_29/figures/calibration.png)
  - [Figure 4 — Frozen-model 2026 resurgence holdout](research/path_a_round2_2026_12_29/figures/holdout_2026.png)
- **Result tables & manifests:** [Round-2 & 2026 holdout tables](research/path_a_round2_2026_12_29/tables/) · [First-round tables](research/path_a_2026_12_29/tables/)
- **Source attribution & licenses:** [SOURCES.md](research/path_a_round2_2026_12_29/SOURCES.md) · [Literature comparison](research/path_a_round2_2026_12_29/LITERATURE.md) · [NB2 derivation](research/path_a_round2_2026_12_29/NB_METHOD.md)

## Headline Findings

1. **2024–2025 development panel:** Adding a mosquito-trait weather suitability index to a fixed ridge model modestly reduced 1-month macro log RMSE (`−0.0335`, 3-month block range `−0.0977` to `+0.0005`; `13/22` monthly wins), but the gain vanished with a 1-month weather reporting delay and reversed under rolling tuning at 3 months (`+0.100`).
2. **Probabilistic calibration & archived forecasts:** Outbreak-contaminated 2023 residuals caused extreme early-2024 ridge upper limits, while tuned per-capita NB2 lowered 3-month WIS yet overpredicted aggregate admissions by `+119.7%`. Rescoring `12,672` archived forecasts across ERA5, MERRA-2, and panel weather confirmed that apparent weather gains depended on model family, weather source, and error metric.
3. **Frozen-model 2026 resurgence holdout (`181,620` admissions):** Under the 2026 resurgence, fixed `history` outperformed every weather model at all three leads (1-month log RMSE `0.653` vs. `0.673` for live suitability and `0.643` for prior-year weather), rolling tuning collapsed into severe underprediction (`−51.8%` at 2 months, `−65.1%` at 3 months), and centered ridge outperformed tuned NB2 on WIS at every lead once 2023 exited the calibration window (`297.8` vs. `430.7` at 1 month; `480.2` vs. `690.9` at 3 months).

## Data Access & Citations

All prepared CC BY 4.0 and NASA POWER datasets needed to verify the study are archived with full citations, license notices, and SHA-256 checksums (`SHA256SUMS.txt`):

- **Google Drive Data Bundle:** `[ADD_GOOGLE_DRIVE_LINK_HERE]` *(upload the local `google_drive_data_bundle/` directory and replace this placeholder)*
- **Upstream primary sources (full details in [SOURCES.md](research/path_a_round2_2026_12_29/SOURCES.md)):**
  - **Dengue admissions & ERA5 weather (2022–2026, CC BY 4.0):** Saha D & Sahajee Prachi P (2026), Mendeley Data V1, DOI [`10.17632/xmkrm5mpjt.1`](https://doi.org/10.17632/xmkrm5mpjt.1); companion comparison citation requested by compilers: Naher N (2026), DOI [`10.17632/z5mvwrfgsz.1`](https://doi.org/10.17632/z5mvwrfgsz.1).
  - **NASA POWER daily weather (2018–2026, unrestricted public reuse):** NASA Langley Research Center POWER Project (Daily API v2.9.7 and v2.10.6).
  - **ERA5 reanalysis:** Modified Copernicus Climate Change Service information (2026) via Open-Meteo (DOI [`10.5281/zenodo.7970649`](https://doi.org/10.5281/zenodo.7970649)), Hersbach et al. (DOI [`10.1002/qj.3803`](https://doi.org/10.1002/qj.3803)), and GeoNames coordinates.
  - **Archived eight-division forecasts (CC BY 4.0):** Rahman MZ & Mohammed N (2026), Zenodo v2.0.1, DOI [`10.5281/zenodo.25581820`](https://doi.org/10.5281/zenodo.25581820); Hasan M, Ifti EJ & Ifty F (2025), Mendeley Data v2, DOI [`10.17632/cgwjshkx5k.2`](https://doi.org/10.17632/cgwjshkx5k.2).
  - **Pinned comparison panel (not redistributed due to missing upstream license):** `prottoy94/Machine_Learning_Project` (commit `fdab7e07f8d6c2bf8c1af03f3c3789db4343d161`), fetched automatically on demand with `--fetch` and verified against `config/input_hashes.json` and `config/admissions_audit_hashes.json`.

## Reproducibility (`uv`)

Requires **Python 3.13** and **[`uv`](https://docs.astral.sh/uv/)**.

```bash
# 1. Install the exact locked environment from uv.lock
uv sync --frozen

# 2. Fetch pinned third-party raw inputs, verify SHA-256 digests,
#    rebuild all 25 CSVs & 3 manifests in scratch space, and run pytest, ruff, and mypy
uv run python scripts/reproduce_all.py --fetch
```

- On **Windows** (with standard Times New Roman and Arial fonts), `reproduce_all.py` runs `research/path_a_round2_2026_12_29/verify_round2.py` to verify all **25 CSVs**, **3 manifests**, **8 graphics**, both markdown files, and both rendered PDFs **byte-for-byte**.
- On **Linux / macOS** (where system font binaries differ), pass `--skip-pdf-bytes` to verify all SHA-256 input hashes, `12,672` archived forecast rescores, **25 CSVs**, **3 manifests**, markdown manuscripts, `pytest`, `ruff`, and `mypy`:

```bash
uv run python scripts/reproduce_all.py --fetch --skip-pdf-bytes
```

### Individual quality checks

```bash
uv run pytest -q -p no:cacheprovider tests research/review_2026_12_28/test_comparison.py research/paper_2026_12_28 research/path_a_2026_12_29 research/path_a_round2_2026_12_29
uv run ruff check src/dengue scripts/reproduce_all.py tests/test_reproduce_all.py research/path_a_round2_2026_12_29
uv run ruff format --check src/dengue scripts/reproduce_all.py tests/test_reproduce_all.py research/path_a_round2_2026_12_29
uv run mypy
uv run mypy research/path_a_round2_2026_12_29
```

## Repository Structure

```text
src/                                  # Core modeling package (dengue, thermal & rainfall kernels)
scripts/reproduce_all.py              # Single-command pinned fetch, verification & test runner
config/                               # SHA-256 input hash manifests and parameter registry
tests/                                # Core package, audit, leakage, and reproducibility tests
research/
  admissions_audit/                   # Daily-to-monthly DGHS admissions reconciliation
  source_audit/                       # Independent NASA POWER verification (2018–2025)
  review_2026_12_28/                  # Initial rolling-origin comparison inputs & checks
  paper_2026_12_28/                   # Frozen baseline one-month panel & manifest
  path_a_2026_12_29/                  # First-round three-horizon study (12 CSVs + manifest)
  path_a_round2_2026_12_29/           # Final study, NB2/ridge calibration, 2026 holdout, figures & PDF
```

## License & Citation

- **Code:** [MIT License](LICENSE)
- **Manuscript text, figures, and derived summary tables:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Citation metadata:** See [CITATION.cff](CITATION.cff)
