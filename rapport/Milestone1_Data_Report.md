# Milestone 1 - Data Inventory, Cleaning, and Exploration

**Project:** Solar irradiance forecasting and solar-zone mapping in Algeria  
**Scope:** Weeks 1-4  
**Data period:** 2015-01-01 to 2024-12-31  
**Current selected sites:** 15, balanced across North, High Plateaux, and Sahara

## 1. Executive summary

This report describes the current data state used to prepare next-day Global Horizontal Irradiance (GHI) forecasts. The working dataset contains 15 sites and 3,653 daily observations per site (54,795 site-days). Seven raw variables are stored for each site, giving 383,565 numeric raw values. The active raw files contain 384 `-999` missing-value codes from the controlled injection exercise (0.1001% of the numeric values). After applying the cleaning rules, the 15 cleaned site files contain 0 missing values.

The final list keeps five sites in each region. The initial High Plateaux candidate Sétif was replaced by M'Sila after the grid-duplicate check found that Béjaïa and Sétif shared the same radiation profile. This keeps the regional balance while avoiding counting that duplicated radiation profile twice.

The mean daily GHI is highest in the Sahara (5.930 kWh/m^2/day) and lowest in the North (5.010). The chronological supervised split contains 32,775 training rows, 10,950 validation rows, and 10,965 frozen test rows.

## 2. Data source and inventory

The notebook requests daily point data from the NASA POWER temporal API for 2015-2024, plus monthly climatology for site comparison. The API provides daily solar and meteorological time series; the selected solar and meteorological products are served at their source grid resolutions. NASA documents the primary radiation grid at 1 degree by 1 degree and meteorology at 0.5 degree by 0.625 degree. This grid structure explains why nearby city coordinates can receive identical radiation series. See [NASA POWER Daily API documentation](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) and [NASA POWER data-source methodology](https://power.larc.nasa.gov/docs/methodology/).

### 2.1 Variables

| Code | Description | Unit | Use |
| --- | --- | --- | --- |
| ALLSKY_SFC_SW_DWN | All-sky surface shortwave downward irradiance (GHI) | kWh/m^2/day | Forecast target and historical features |
| CLRSKY_SFC_SW_DWN | Clear-sky surface shortwave downward irradiance | kWh/m^2/day | Clear-sky reference and baseline |
| ALLSKY_KT | All-sky clearness index | dimensionless | Sky-condition feature |
| T2M | Air temperature at 2 m | C | Weather feature |
| RH2M | Relative humidity at 2 m | % | Weather feature |
| WS2M | Wind speed at 2 m | m/s | Weather feature |
| PRECTOTCORR | Corrected precipitation | mm/day | Audited and cleaned weather variable |

`PRECTOTCORR` was added to the working dataset after older cached files were found without it. Each of the 15 active complete raw files now includes that column. The notebook keeps the earlier source files in `data/raw_original` and uses one complete working CSV per site in `data/raw`.

### 2.2 Final site list and duplicate resolution

| Region | Site | Wilaya | Latitude (N) | Longitude (E) |
| --- | --- | --- | --- | --- |
| North | Alger | Alger | 36.75 | 3.06 |
| North | Oran | Oran | 35.70 | -0.63 |
| North | Annaba | Annaba | 36.90 | 7.77 |
| North | Béjaïa | Béjaïa | 36.75 | 5.08 |
| North | Tlemcen | Tlemcen | 34.88 | -1.32 |
| High Plateaux | Constantine | Constantine | 36.37 | 6.61 |
| High Plateaux | Batna | Batna | 35.56 | 6.17 |
| High Plateaux | Djelfa | Djelfa | 34.67 | 3.26 |
| High Plateaux | Tiaret | Tiaret | 35.37 | 1.32 |
| Sahara | Biskra | Biskra | 34.85 | 5.73 |
| Sahara | Ghardaïa | Ghardaïa | 32.49 | 3.67 |
| Sahara | Béchar | Béchar | 31.62 | -2.22 |
| Sahara | Adrar | Adrar | 27.87 | -0.29 |
| Sahara | Tamanrasset | Tamanrasset | 22.79 | 5.52 |
| High Plateaux | M'Sila | M'Sila | 35.70 | 4.54 |

The duplicate check compared the 12 monthly climatology values. Béjaïa and Sétif were the duplicate pair in the original candidate list. Sétif was removed and replaced by M'Sila, a High Plateaux backup site. The final list and per-site analysis tables therefore use M'Sila; Sétif is not included in the final 15-site dataset. The six documented backups are Skikda, Mostaganem, M'Sila, El Bayadh, Ouargla, and In Salah.

## 3. Missing-value audit and cleaning (Week 3)

### 3.1 Controlled missingness exercise

The script `inject_missing_values.py` uses seed 42 and selects a pooled, global sample of valid numeric cells from the 15 complete raw files. The current run placed 384 sentinels across 383,565 eligible numeric values, a rate of 0.1001% (approximately 1 in 1,000). The exercise is synthetic: it tests the pipeline and does not mean NASA reported these observations as missing. The script saves pristine complete-file baselines under `data/raw_original`; `python inject_missing_values.py --restore` restores them.

| Site | Region | Injected -999 values | Longest GHI gap (days) |
| --- | --- | --- | --- |
| Alger | North | 30 | 1 |
| Oran | North | 34 | 1 |
| Annaba | North | 27 | 1 |
| Béjaïa | North | 19 | 1 |
| Tlemcen | North | 25 | 1 |
| Constantine | High Plateaux | 26 | 1 |
| Batna | High Plateaux | 20 | 1 |
| Djelfa | High Plateaux | 25 | 1 |
| Tiaret | High Plateaux | 18 | 1 |
| Biskra | Sahara | 36 | 1 |
| Ghardaïa | Sahara | 25 | 1 |
| Béchar | Sahara | 31 | 1 |
| Adrar | Sahara | 18 | 1 |
| Tamanrasset | Sahara | 24 | 1 |
| M'Sila | High Plateaux | 26 | 1 |

### 3.2 Cleaning policy

1. Replace `-999` and `-999.0` with `NaN` in memory; align each series to the continuous daily calendar.
2. Interpolate short internal gaps of one to three days using time interpolation. Do not extrapolate at the start or end of the series. Longer gaps remain missing and are excluded when supervised features are built.
3. Apply physical bounds: GHI and clear-sky GHI are nonnegative; `ALLSKY_KT` is limited to [0, 1]; `RH2M` to [0, 100]; wind and precipitation are nonnegative.
4. Derive the clear-sky index `Kc = GHI / clear-sky GHI` only when clear-sky GHI exceeds 0.1, then clip it to [0, 1.2].
5. Write cleaned site files to `data/clean`; do not edit the preserved source files in `data/raw_original`.

The current cleaning outputs have 0 remaining null cells across the 15 site files. The audit shows no GHI missing run longer than 1 day(s), so the configured short-gap interpolation resolved all injected gaps in this run.

## 4. Exploratory data analysis (Week 4)

### 4.1 Per-site solar statistics

All figures below are computed from the current cleaned site files. Means and standard deviations are daily values over 2015-2024.

| Site | Region | Mean GHI | Std GHI | Min-Max GHI | Mean Kc | Mean Kt |
| --- | --- | --- | --- | --- | --- | --- |
| Alger | North | 4.923 | 2.149 | 0.45-8.88 | 0.835 | 0.587 |
| Oran | North | 5.091 | 1.993 | 0.64-8.88 | 0.863 | 0.606 |
| Annaba | North | 4.825 | 2.154 | 0.36-8.77 | 0.819 | 0.574 |
| Béjaïa | North | 4.836 | 2.132 | 0.43-8.81 | 0.816 | 0.576 |
| Tlemcen | North | 5.377 | 2.003 | 0.56-9.06 | 0.872 | 0.634 |
| Constantine | High Plateaux | 4.860 | 2.141 | 0.41-8.83 | 0.823 | 0.579 |
| Batna | High Plateaux | 5.058 | 1.988 | 0.88-8.97 | 0.842 | 0.602 |
| Djelfa | High Plateaux | 5.445 | 1.944 | 0.85-9.02 | 0.885 | 0.644 |
| Tiaret | High Plateaux | 5.089 | 2.099 | 0.58-8.96 | 0.842 | 0.603 |
| Biskra | Sahara | 5.516 | 1.908 | 0.72-8.87 | 0.919 | 0.653 |
| Ghardaïa | Sahara | 5.803 | 1.770 | 1.27-9.00 | 0.938 | 0.676 |
| Béchar | Sahara | 5.872 | 1.698 | 0.99-8.95 | 0.934 | 0.679 |
| Adrar | Sahara | 6.068 | 1.539 | 1.35-8.73 | 0.956 | 0.677 |
| Tamanrasset | Sahara | 6.390 | 1.249 | 1.20-8.74 | 0.937 | 0.690 |
| M'Sila | High Plateaux | 5.288 | 2.046 | 0.70-8.89 | 0.879 | 0.628 |

### 4.2 Regional profile

| Region | Mean daily GHI | Mean site SD | Mean Kc | Mean Kt | Mean T2M (C) | Mean RH2M (%) |
| --- | --- | --- | --- | --- | --- | --- |
| High Plateaux | 5.148 | 2.044 | 0.854 | 0.611 | 16.93 | 56.6 |
| North | 5.010 | 2.086 | 0.841 | 0.596 | 19.43 | 67.5 |
| Sahara | 5.930 | 1.633 | 0.937 | 0.675 | 22.04 | 32.5 |

The Sahara has the highest average daily GHI and highest mean clearness index. Its average day-to-day GHI standard deviation is lower than in the North. The North has the highest average relative humidity. These are descriptive differences across the selected sites, not proof that region alone causes the observed differences.

![Daily GHI exploration by region](../report/figures/week4_eda_regions.png)

The notebook's monthly GHI boxplot uses one-unit y-axis intervals in kWh/m^2/day. The main radiation unit is daily energy per area; it is not kWh/m^2/hour.

### 4.3 Weather-variable averages

| Site | T2M (C) | RH2M (%) | WS2M (m/s) | PRECTOTCORR (mm/day) |
| --- | --- | --- | --- | --- |
| Alger | 19.67 | 73.8 | 4.04 | 1.389 |
| Oran | 19.42 | 62.8 | 2.95 | 1.098 |
| Annaba | 19.73 | 70.9 | 3.37 | 1.870 |
| Béjaïa | 19.96 | 72.1 | 3.64 | 1.525 |
| Tlemcen | 18.37 | 57.9 | 2.93 | 1.082 |
| Constantine | 17.43 | 64.6 | 2.36 | 1.657 |
| Batna | 14.44 | 58.8 | 2.13 | 1.016 |
| Djelfa | 16.47 | 50.4 | 3.29 | 0.590 |
| Tiaret | 17.51 | 56.6 | 2.74 | 1.421 |
| Biskra | 20.77 | 44.1 | 2.66 | 0.477 |
| Ghardaïa | 21.30 | 37.1 | 3.06 | 0.169 |
| Béchar | 21.98 | 33.1 | 2.90 | 0.225 |
| Adrar | 26.04 | 23.4 | 3.31 | 0.069 |
| Tamanrasset | 20.10 | 24.6 | 3.08 | 0.588 |
| M'Sila | 18.78 | 52.5 | 2.71 | 0.813 |

## 5. Forecasting preparation (Week 4)

The target is next-day GHI. At issue date J, the feature set contains 17 predictors:

- Two calendar terms: sine and cosine of the target date's day of year.
- Seven GHI values: GHI on day J plus values from the six preceding days.
- Two rolling statistics: seven-day mean and standard deviation ending on J.
- Six day-J variables: clear-sky index, clearness index, clear-sky GHI, temperature, relative humidity, and wind speed.

Only `cible = GHI.shift(-1)` is the forecast target. Tomorrow's clear-sky GHI is retained only for the clear-sky persistence baseline and is not included in the model predictors. Leakage checks assert that each feature row is dated before its target and that GHI today is not copied into the target.

### 5.1 Chronological split

The split is based on target date and keeps all future observations out of model fitting. Each site contributes 2,185 train, 730 validation, and 731 frozen test examples.

| Partition | Target-date period | Total rows | Rows per site |
| --- | --- | --- | --- |
| Train | 2015-01-08 to 2020-12-31 | 32775 | 2185 |
| Validation | 2021-01-01 to 2022-12-31 | 10950 | 730 |
| Frozen test | 2023-01-01 to 2024-12-31 | 10965 | 731 |

The test window is 2023-2024 and remains reserved for final evaluation. Validation results should not be described as test performance.

## 6. Limitations and handoff

NASA POWER provides gridded products, not measurements at a local ground station. Grid resolution smooths local terrain, shade, fog, dust, and other small-scale effects. The site substitution removes the identified duplicate pair from the final sample, but the grid-based nature of the source still limits local interpretation.

The next project step is to compare simple baselines and forecasting models on the validation period, then tune models without using the frozen test set. The saved validation results and planned continuation are documented in `Week4_Onward_Detailed_Documentation.md`.

## References

- [NASA POWER Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- [NASA POWER data methodology](https://power.larc.nasa.gov/docs/methodology/)
- [NASA POWER solar data sources and resolution](https://power.larc.nasa.gov/docs/methodology/data/sources_fluxes/)
- [NASA POWER meteorological data sources](https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/)

