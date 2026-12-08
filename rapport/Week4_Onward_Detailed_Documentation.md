# Detailed Project Documentation: Week 4 Onward

**Project:** Solar Irradiance Forecasting and Solar Zones in Algeria  
**Notebook:** `Project1_Notebook_ENRICHED_English.ipynb`  
**Dataset:** 15 sites, 2015-2024, current cleaned outputs  
**Report state:** Weeks 4-6 have saved analysis artifacts; Weeks 7-12 are documented as planned work where no result file is present.

## 1. Current dataset and site decision

The final dataset contains 15 locations balanced across North, High Plateaux, and Sahara. The candidate list originally included Sétif. The grid-duplicate check found that Béjaïa and Sétif shared the same monthly radiation climatology; Sétif was therefore replaced by the High Plateaux backup M'Sila. The current site list, split tables, and clean-file summaries include M'Sila and exclude Sétif.

Seven daily variables are retained: GHI, clear-sky GHI, `ALLSKY_KT`, temperature, relative humidity, wind speed, and corrected precipitation. The selected GHI unit is kWh/m^2/day. The current raw files contain 384 `-999` markers across 383,565 numeric cells (0.1001%); the current clean site files contain no null values. Synthetic missingness is used to verify cleaning, not presented as an observation from NASA.

## 2. Week 4 - Explore the daily series

### 2.1 Questions and results

The exploratory analysis checks spatial and seasonal differences using the 2015-2024 cleaned time series. Site averages below are per-day means; the standard deviation is the within-site daily GHI standard deviation.

| Region | Mean daily GHI | Mean site SD | Mean Kc | Mean Kt | Mean T2M (C) | Mean RH2M (%) |
| --- | --- | --- | --- | --- | --- | --- |
| High Plateaux | 5.148 | 2.044 | 0.854 | 0.611 | 16.93 | 56.6 |
| North | 5.010 | 2.086 | 0.841 | 0.596 | 19.43 | 67.5 |
| Sahara | 5.930 | 1.633 | 0.937 | 0.675 | 22.04 | 32.5 |

- **Highest mean site GHI:** Tamanrasset (6.390 kWh/m^2/day).
- **Lowest mean site GHI:** Annaba (4.825 kWh/m^2/day).
- The Sahara group has the highest regional mean GHI (5.930) and mean Kc (0.937).
- North has the highest regional average GHI standard deviation (2.086); Sahara is lowest (1.633).
- Seasonal plots show a yearly cycle, with lower winter radiation and higher summer radiation. These gridded averages do not resolve local cloud or terrain effects.

![Week 4 regional GHI exploration](../report/figures/week4_eda_regions.png)

The monthly GHI boxplot is configured with one-unit tick spacing on its y-axis, in kWh/m^2/day.

### 2.2 Site-level GHI and weather summary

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

### 2.3 Missing-value exercise carried into Week 4

The script `inject_missing_values.py` selects 384 valid numeric cells globally from the 15 complete raw files using seed 42. It writes `-999` sentinels into the working complete files and stores pristine baselines in `data/raw_original`. The cleaning cell converts the sentinels to `NaN`, interpolates short internal gaps, clips physical ranges, derives Kc, and writes the cleaned files.

The current audit records these injected counts per site:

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

The longest consecutive GHI gap is 1 day(s), and the current clean site files contain 0 nulls. To reproduce the workflow, run `python inject_missing_values.py`, then run the notebook from Section C onward. To restore pristine raw files, run `python inject_missing_values.py --restore` and rerun the notebook.

## 3. Week 4 - Forecast features and leakage control

### 3.1 Prediction definition

Each row represents information available at day J and predicts `cible`, the GHI value at J+1. The selected 17 predictors are:

| Feature group | Contents | Count |
| --- | --- | ---: |
| Calendar | Sine/cosine of the target date day-of-year | 2 |
| Recent GHI | GHI at J and at J-1 through J-6 | 7 |
| Rolling GHI | 7-day mean and standard deviation through J | 2 |
| Day-J weather | Kc, Kt, clear-sky GHI, T2M, RH2M, WS2M | 6 |
| **Total** |  | **17** |

The calendar position of tomorrow is known in advance. All measured weather and GHI predictors stop at day J. Tomorrow's clear-sky GHI is kept only for the clear-sky persistence baseline; it is excluded from `FEATURES`. The notebook checks for date ordering, target duplication, and perfect feature-target correlation. It also demonstrates how using tomorrow's observed temperature or Kt would leak future information.

### 3.2 Time split

The split uses target dates, never random shuffling. The first six days establish the seven-day rolling window and the final date has no next-day target. This leaves 3,646 usable examples per site.

| Partition | Target-date period | Total rows | Rows per site |
| --- | --- | --- | --- |
| Train | 2015-01-08 to 2020-12-31 | 32775 | 2185 |
| Validation | 2021-01-01 to 2022-12-31 | 10950 | 730 |
| Frozen test | 2023-01-01 to 2024-12-31 | 10965 | 731 |

Totals are 32,775 train, 10,950 validation, and 10,965 test rows. The 2023-2024 test set is explicitly frozen; the saved result files in this report are validation results, not test results.

## 4. Week 5 - Baselines on validation

Three baselines are saved for each of 15 sites (45 site-model rows):

1. **Persistence:** tomorrow's GHI is estimated as today's GHI.
2. **Clear-sky persistence:** today's clear-sky attenuation is carried forward against tomorrow's clear-sky reference.
3. **Climatology:** a historical climatological reference baseline.

The table reports the arithmetic mean of the per-site validation metrics. MAE and RMSE are in kWh/m^2/day. Skill is `1 - model RMSE / persistence RMSE`; persistence therefore has a skill score of zero by definition.

| Model | Mean MAE | Mean RMSE | Mean R2 | Mean skill vs persistence |
| --- | --- | --- | --- | --- |
| ClearSky_Persistence | 0.566 | 0.893 | 0.774 | 0.124 |
| Persistence | 0.682 | 1.016 | 0.707 | 0.000 |
| Climatology | 0.785 | 1.066 | 0.676 | -0.048 |

Clear-sky persistence has the lowest average RMSE of the three Week 5 baselines. Climatology has a negative mean skill score, so it does not improve on persistence by RMSE on this validation set.

![Week 5 validation baseline results](../report/figures/week5_baselines_rmse.png)

## 5. Week 6 - Tree-model comparison

The saved comparison contains 75 validation rows: three baselines plus Random Forest and Gradient Boosting, each evaluated at 15 sites. The following table reports average per-site metrics.

| Model | Mean MAE | Mean RMSE | Mean R2 | Mean skill vs persistence |
| --- | --- | --- | --- | --- |
| GradientBoosting | 0.629 | 0.867 | 0.786 | 0.146 |
| RandomForest | 0.652 | 0.882 | 0.779 | 0.131 |
| ClearSky_Persistence | 0.566 | 0.893 | 0.774 | 0.124 |
| Persistence | 0.682 | 1.016 | 0.707 | 0.000 |
| Climatology | 0.785 | 1.066 | 0.676 | -0.048 |

Gradient Boosting has the lowest mean RMSE among the five compared methods (0.867 kWh/m^2/day) and positive mean skill versus persistence (0.146). It has the lowest site RMSE at 13 of 15 locations; Clear-Sky Persistence is lowest at 2.

| Model with lowest site RMSE | Sites |
| --- | --- |
| GradientBoosting | 13 |
| ClearSky_Persistence | 2 |

This is a validation comparison. It does not establish performance on the frozen 2023-2024 test period. Per-site results and skill scores are in `rapport/week6_comparison_val.csv`.

![Week 6 validation skill scores](../report/figures/week6_skill_score.png)

## 6. Week 7-8 - Planned model tuning and selection

No separate tuning-results file is present in the current report folder. The next analysis should:

1. Tune Random Forest and Gradient Boosting using only training and validation data, or a chronological `TimeSeriesSplit` within the training window.
2. Record each parameter set and validation score so the choice can be reproduced.
3. Compare each selected model with persistence and clear-sky persistence, including per-site MAE, RMSE, and skill score.
4. Select a final forecasting model without looking at 2023-2024 test results.

## 7. Week 9-10 - Planned solar-zone clustering

The intended site representation is the 12 monthly climatological GHI values. The workflow should standardize those 12 columns, compare K-means and hierarchical clustering, choose the number of zones using diagnostics such as elbow and silhouette scores, then map and interpret the groups. The final site set already substitutes M'Sila for Sétif to avoid giving the duplicated Béjaïa-Sétif radiation profile extra weight.

No final clustering assignments or selected cluster count are present in the current output files; this section is a plan, not a reported result.

## 8. Week 11-12 - Planned synthesis and delivery

The final synthesis should combine the regional solar-resource findings, the selected forecasting model, cluster maps, data limitations, and per-site error analysis. The frozen test set should be evaluated once after model selection. The report should label validation and test results separately and state that NASA POWER provides gridded estimates rather than local station measurements.

## 9. Reproducibility and artifact map

| Artifact | Purpose |
| --- | --- |
| `inject_missing_values.py` | Adds the reproducible global 1/1000 missingness sample; supports `--restore`. |
| `data/raw/*_complete_raw.csv` | Complete working raw inputs used by the notebook. |
| `data/raw_original/*_complete_raw.csv` | Pristine baselines saved by the injection script. |
| `data/clean/*_clean.csv` | Cleaned daily site series with Kc. |
| `data/clean/train.csv`, `val.csv`, `test.csv` | Supervised chronological partitions. |
| `rapport/week4_eda_summary.csv` | Per-site Week 4 summary. |
| `rapport/week4_split_summary.csv` | Per-site sample counts by split. |
| `rapport/week5_baselines_val.csv` | Week 5 baseline validation metrics. |
| `rapport/week6_comparison_val.csv` | Week 6 baseline and tree-model validation metrics. |

## 10. Source references

- [NASA POWER Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- [NASA POWER temporal services](https://power.larc.nasa.gov/docs/services/api/temporal/)
- [NASA POWER solar data source and grid resolution](https://power.larc.nasa.gov/docs/methodology/data/sources_fluxes/)
- [NASA POWER meteorological source and precipitation notes](https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/)

