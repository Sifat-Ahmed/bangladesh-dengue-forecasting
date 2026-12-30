# Dhaka Dengue Intervention Digital Twin — v0.6

This is the first frozen, reproducible baseline package for a Bangladesh-focused computational study comparing dengue vector-control strategies.

## What is included
- `data/dengue_monthly_bangladesh_2019_2025_vetted.csv`
  - internally consistent national monthly admitted-case series;
  - 2019-2024 from published DGHS-derived tables;
  - 2025 Jan-Nov from DGHS-quoted contemporary reporting;
  - 2025 December currently derived from the final annual total.
- `data/dengue_annual_bangladesh_anchor.csv`
  - annual validation anchors.
- `data/data_registry.csv`
  - planned epidemiological, serological, entomological, climate, population and cost inputs.
- `config/parameter_registry_v0_1.csv`
  - first prior/parameter registry with provenance and caveats.
- `research/model_spec_v0_1.md`
  - frozen mathematical architecture and validation/optimization plan.
- `research/source_audit_v0_1.md`
  - surveillance discrepancies and rules for source prioritization.
- `src/thermal.py`
  - published temperature-response curves.
- `src/baseline_model.py`
  - minimal executable host-vector state-transition skeleton.
- `tests/`
  - data-total validation and model smoke tests.

## Important modeling rule
DGHS observations are hospital admissions. They are not equated with total infections.
The fitted research model will therefore use an explicit observation/reporting layer constrained by serology.

## Immediate next milestones
1. Acquire and harmonize daily ERA5-Land + CHIRPS climate series for Dhaka.
2. Build stable 1-km Dhaka spatial grid and population raster aggregation.
3. Reconstruct a validated daily/weekly DGHS series; do not use the W54/W55 scraper output.
4. Implement the baseline climate-driven mosquito + infection-order model.
5. Perform prior-predictive checks and simulation-based calibration.
6. Fit 2019-2023; hold 2024-2025 out.
7. Only after baseline validation, activate Wolbachia/SIT/self-limiting intervention modules.

## Safety/scope
The project models population-level observable effects and public-health outcomes.
It intentionally contains no procedural instructions for engineering or releasing mosquitoes.


## v0.6 additions
- Out-of-sample 2024–2025 statistical benchmarks.
- Benchmark prediction/metric CSVs and diagnostic plot.
- NASA POWER daily climate download adapter for central Dhaka.
- Monthly climate feature engineering with 1–2 month lags.
- Explicit rejection of an unstable recursive lag-12 benchmark.


## v0.6 additions
- PMC-AWS discovery/downloader for the PLOS open meteorological supplement.
- Strict supplement-schema normalizer that refuses ambiguous column guesses.
- Mechanistic temperature/vectorial kernel plus candidate nonlinear rainfall habitat response.
- Literature-constrained candidate climate lags (temperature 1–3 months; rain 1–3; humidity 1–2).
- Explicit NB2 hospital-admission observation likelihood.
- Semi-mechanistic monthly climate baseline for development and benchmarking.
- Synthetic predictive-recovery test.
- Hard real-data held-out gate against the frozen v0.2 Fourier benchmark.
- Explicit prohibition on synthetic climate fallback in real-data validation.


## v0.6 additions
- First real eight-division held-out panel validation.
- 2022 -> 2023 model-family selection, then frozen 2024–Oct 2025 test.
- Same-data comparison of seasonal, state-only, climate-only and climate+state models.
- Source QA that rejects a public weather file with repeated 2024–2025 constants.
- Climate gate explicitly marked FAILED because climate improves timing but not amplitude versus state-only.
- Dhaka held-out prediction CSV and diagnostic plot.
- Next stage redirected toward immunity/serotype/reporting states before intervention simulation.


## v0.6 additions
- Evidence-constrained DENV1–4 serotype schedule for Dhaka.
- Four-component serotype exposure-memory prototype.
- Late-2023 model-selection gate and frozen 2024–Oct 2025 evaluation.
- Explicit rejection of a case-derived immunity model after severe held-out over-suppression.
- Bounded susceptibility experiment showing immunity is not identifiable from this short admission series alone.
- Research-hygiene rule: 2024–2025 may no longer be used for future model selection.
- Next stage: externally informed primary/secondary infection state-space model with 2026/spatial holdout.


## v0.6 additions
- Fresh Jan–Aug 2026 national holdout.
- External dominant-serotype chronology through 2026.
- Rolling 2023/2024/2025 model-family validation.
- Coarse serotype-switch benchmark.
- Strong exploratory 2026 signal from the simple switch model, but explicit rejection of cherry-picking because the flexible model won rolling CV.
- Jan–Aug 2026 now consumed as test; Sep–Dec 2026 reserved prospectively.
