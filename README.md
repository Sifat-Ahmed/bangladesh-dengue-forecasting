# Does weather improve forecasts of dengue admissions in Bangladesh? A comparison across three horizons

[![CI](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/actions/workflows/ci.yml/badge.svg)](https://github.com/Sifat-Ahmed/bangladesh-dengue-forecasting/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25823281.svg)](https://doi.org/10.5281/zenodo.25823281)
[![License: MIT](https://img.shields.io/badge/Code_License-MIT-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/Data_&_Figures-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Code, data-verification pipelines, result tables, and figures accompanying the study **"Does weather improve forecasts of dengue admissions in Bangladesh? A comparison across three horizons."**

We evaluate weather-assisted and history-only dengue hospital-admission forecasts across Bangladesh's eight administrative divisions at 1-, 2-, and 3-month horizons across the **2024–2025 development panel** (`171,076` admissions; `176` division-months per lead) and a **retrospective 2026 rolling evaluation under frozen procedures** (`181,620` admissions across January–November 2026, including `145,774` during September–November 2026).

*(Note: The unpublished draft manuscript is intentionally excluded from this repository prior to preprint/journal release. All source code, tables, manifests, and figures needed to reproduce every quantitative result are included below.)*

## Key Artifacts

- **Main figures:**
  - [Figure 1 — 2024–2025 division trajectories](research/path_a_round2_2026_12_29/figures/trajectories.png)
  - [Figure 2 — Paired log-RMSE contrasts](research/path_a_round2_2026_12_29/figures/paired.png)
  - [Figure 3 — Probabilistic calibration & rank histograms](research/path_a_round2_2026_12_29/figures/calibration.png)
  - [Figure 4 — Frozen-model 2026 resurgence evaluation](research/path_a_round2_2026_12_29/figures/holdout_2026.png)
- **Result tables & manifests:** [Round-2 & 2026 holdout tables](research/path_a_round2_2026_12_29/tables/) · [First-round tables](research/path_a_2026_12_29/tables/)
- **Documentation & attribution:** [Source terms & licenses](research/path_a_round2_2026_12_29/SOURCES.md) · [Literature comparison](research/path_a_round2_2026_12_29/LITERATURE.md) · [NB2 derivation](research/path_a_round2_2026_12_29/NB_METHOD.md)

## Summary of Findings

1. **Simple baselines & 2024–2025 development panel:** At 1 month, history-only ridge decisively outperformed persistence (`1.162`), seasonal-naïve (`1.550`), and expanding log-/count-scale monthly climatology (`1.351`/`1.398`) on macro log RMSE (`0.672`) and centered WIS (`212.0`). Adding the suitability-assisted predictors (biological suitability index, humidity, and wind) to fixed ridge modestly reduced 1-month macro log RMSE (`−0.0335`, 3-month block range `−0.0977` to `+0.0005`; `13/22` monthly wins), but added little over auxiliary humidity and wind alone (`−0.0152`, MAE `289.7` vs. `276.1`), vanished when refitted with 1-month-older weather (`0.7165` vs. `0.6716`), and worsened error at 2 (`+0.0083`) and 3 (`+0.0638`) months.
2. **Retrospective 2026 rolling evaluation under frozen procedures (`181,620` admissions):** In January–November 2026, history-only ridge again beat every simple baseline at 1 month (`0.653` vs. `0.840–1.307` log RMSE; WIS `297.8` vs. `456.7–662.4`), while count-mean climatology became competitive at 3 months (`0.840` log RMSE, WIS `480.8` vs. `0.894` and `480.2` for ridge, though fixed NB2 rate history remained lower at `0.768` with `+4.1%` bias). Within both fixed ridge and fixed NB2 rate families, adding suitability worsened 2026 macro log RMSE at all three leads (fixed ridge: `0.653` vs. `0.673` at 1m, `0.834` vs. `0.891` at 2m, `0.894` vs. `0.927` at 3m; fixed NB2 rate: `0.629` vs. `0.678`, `0.746` vs. `0.862`, `0.768` vs. `0.820`). Rolling penalty tuning worsened 2- and 3-month surge underprediction (`−25.0%` to `−50.5%` at 2m and `−35.2%` to `−67.4%` at 3m during September–November).
3. **Probabilistic calibration sensitivity & archived forecasts:** A sensitivity analysis across all six period-by-lead fixed-ridge contrasts showed that uncentered scaled residuals act as a rolling location adjustment that reversed the count-WIS ranking in 1 of 6 comparisons (1-month 2026: `281.5` vs. `315.1`, `−33.6` uncentered vs. `312.4` vs. `297.8`, `+14.6` centered; shift `+48.2`, exact 3-month range `−4.2` to `+112.4`), driven largely by correcting the larger negative point bias of the suitability-assisted model (`−24.7%` vs. `−14.6%`; point MAE `551.2` vs. `454.0`) during September–November, while log WIS favored history-only under both rules. Rescoring `12,672` archived forecasts across ERA5, MERRA-2, and panel weather confirmed that apparent weather gains depended on model family, weather product, and error metric.

## Data Access & Citations

All prepared CC BY 4.0 and NASA POWER datasets used to verify the study are archived with full citations, license notices, and SHA-256 checksums (`SHA256SUMS.txt`):

- **Google Drive Data Bundle:** [Download prepared datasets, citations, and SHA-256 checksums](https://drive.google.com/drive/folders/1qAffksBVVHzr0vwe1V6TwTMd1D6czVfH?usp=drive_link)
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

# 2. Fetch pinned external inputs, verify SHA-256 digests, rebuild all 37 CSVs
#    in scratch space, and run pytest, ruff, and mypy
uv run python scripts/reproduce_all.py --fetch --skip-pdf-bytes

# 3. Optional: rebuild monthly 2022–2026 admissions and ERA5 panels directly
#    from the four pinned Mendeley V1 daily CSVs (doi:10.17632/xmkrm5mpjt.1)
uv run --frozen python research/path_a_round2_2026_12_29/holdout/prepare_holdout.py \
  --raw-dir /path/to/mendeley_v1_raw --out-dir /tmp/rebuilt_holdout
```

When unpublished draft templates are present locally on Windows, omitting `--skip-pdf-bytes` also verifies all rendered figures and PDFs byte-for-byte via `verify_round2.py`.

### Individual quality checks

```bash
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
  path_a_round2_2026_12_29/           # Final study, NB2/ridge calibration, 2026 holdout & figures
```

## License & Citation

- **Archival Code & Results (Zenodo):** Latest release archived on Zenodo via GitHub releases (prior v1.1.0 DOI: [`10.5281/zenodo.25823281`](https://doi.org/10.5281/zenodo.25823281); v1.0.0 DOI: [`10.5281/zenodo.25798536`](https://doi.org/10.5281/zenodo.25798536))
- **Code:** [MIT License](LICENSE)
- **Figures and derived summary tables:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Citation metadata:** See [CITATION.cff](CITATION.cff)
