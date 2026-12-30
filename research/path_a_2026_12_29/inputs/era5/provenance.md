# ERA5 weather for Bangladesh, January 2022 through October 2025

The two files isolate a change in the locations used to summarize one weather product. Both contain 368 rows, one per division and calendar month, with the same keys as the admissions panel. These are retrospective reanalysis exposures. Availability at an earlier prediction date has not been established.

## Source and attribution

Saha, Durjoy and Protiti Sahajee Prachi (2026). [Daily District-Level Dengue Hospitalisations, Deaths and ERA5 Weather in Bangladesh, 2022–2026](https://data.mendeley.com/datasets/xmkrm5mpjt/1). Mendeley Data V1, published 10 December 2026. [DOI 10.17632/xmkrm5mpjt.1](https://doi.org/10.17632/xmkrm5mpjt.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The authors acknowledge the earlier admissions compilation by [Naher (2026)](https://doi.org/10.17632/z5mvwrfgsz.1). This conversion uses only weather, geography and their documentation.

Contains modified Copernicus Climate Change Service information (2026). Neither the European Commission nor ECMWF is responsible for any use of this information. ERA5 is described by [Hersbach et al. (2020)](https://doi.org/10.1002/qj.3803). Weather was provided through [Open-Meteo](https://doi.org/10.5281/zenodo.7970649) and coordinates through [GeoNames](https://www.geonames.org/), both credited under CC BY 4.0 in the source README. Changes here include selecting dates and districts, aggregating, converting wind units and deriving daily temperature measures.

## Spatial coverage

The V1 README specifies daily ERA5 at district headquarters via the Open-Meteo Historical Weather API with `models=era5` and local time `Asia/Dhaka`. [Open-Meteo documents](https://open-meteo.com/en/docs/historical-weather-api) a 0.25° ERA5 grid and a separate 0.1° ERA5-Land product. All archived grid coordinates fall on the 0.25° lattice. The file records API values at selected coordinates, which can include Open-Meteo elevation adjustments.

- `monthly.csv` averages districts equally within each division. Dhaka City has the same coordinates and identical daily weather as Dhaka district, so we retained Dhaka district once. The 64 districts map to 59 distinct grid cells. Five pairs share cells, each retained at district weight.
- `headquarters.csv` uses the headquarters of the district with the same name as each division. This gives one location per division under the same ERA5 processing.
- `sites.csv` lists requested coordinates, returned grid points, the source match quality and the eight selected locations. Kishoreganj and Moulvibazar carry the source flag `division_only`. We retained both as published. No administrative boundary or population weights were applied. Neither scheme measures individual or population exposure.

## Conversion

On each local day we calculated the arithmetic mean over selected district headquarters within each division. We then aggregated days as follows. Units and field names follow the source workbook.

| Output | Calculation |
| --- | --- |
| `temperature_c` | Monthly mean of daily mean 2 m air temperature in °C |
| `rain_mm` | Sum of daily total precipitation in mm, including any snow water equivalent |
| `humidity_percent` | Monthly mean of daily mean 2 m relative humidity in percent |
| `wind_ms` | Monthly mean of **daily maximum** 10 m wind speed, converting km/h to m/s by dividing by 3.6. This differs from a mean wind measure. |
| `daily_mean_kernel` | Monthly average of `climate_mechanism.temperature_vectorial_kernel` evaluated at each day's division mean temperature. The nonlinear function is applied after spatial averaging and before monthly averaging. |
| `dtr_c` | Monthly mean of district daily maximum minus daily minimum 2 m temperature in °C |

The archive supplied complete data on all 1,400 days, including leap day, for 89,600 district-days after excluding the redundant city series. We used no imputation. All six fields were independently recomputed from daily rows for both panels and all keys matched the earlier panel. A [direct Open-Meteo check for Rangpur on 28 October 2024](https://archive-api.open-meteo.com/v1/archive?latitude=25.74664&longitude=89.25166&start_date=2024-10-28&end_date=2024-10-28&models=era5&timezone=Asia%2FDhaka&daily=temperature_2m_mean,precipitation_sum,relative_humidity_2m_mean,wind_speed_10m_max) returned the same grid point (25.75° N, 89.25° E), temperature (27.6 °C), precipitation (0 mm), humidity (82%) and maximum wind (6.5 km/h). This checks a single point and day against the provider.

## Reproduction

On 29 December 2026 we recorded public file links, lengths and SHA-256 digests from [Mendeley metadata](https://data.mendeley.com/public-api/datasets/xmkrm5mpjt) in [sources.csv](sources.csv). All four downloads matched those digests. The frozen file identifiers allow reuse even if the metadata endpoint later defaults to a different version.

Run from the project root with the installed project and development dependencies.

```powershell
$dir = 'research/path_a_2026_12_29/inputs/era5'
.venv/Scripts/python "$dir/prepare_era5.py"
.venv/Scripts/python -m pytest -q "$dir/test_prepare_era5.py"
```

The script validates the four V1 files in memory and writes only the two panels and the site list. For offline use, pass `--source-dir` followed by a directory containing those four files under their original names. The published archive supplies the weather values. The independent API check is unnecessary for reproduction.
