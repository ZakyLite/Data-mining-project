# Milestone 1 — Data Inventory, Cleaning & Exploration Report
**Project 1:** Solar Irradiance Forecasting and Solar-Zone Mapping of Algerian Sites Using Data Mining  
**Collaboration:** Eurl ARCHEDITECH × ENSIA (2026–2027) · **Supervision:** Dr Mustapha Hatti & Dr Sonia Griche-Hedli  
**Scope:** Weeks 1–4 (Data Acquisition, Audit & Cleaning, Exploratory Analysis, Feature Engineering & Chronological Split)

---

## 1. Executive Summary
This report documents **Dataset v1** built for short-term (next-day) Global Horizontal Irradiance (GHI) forecasting and solar-zone mapping across Algeria. Daily meteorological and solar radiation time series were acquired from the **NASA POWER API** over **10 consecutive years (`2015-01-01` to `2024-12-31`, `3,653` days/site)** for **15 primary Algerian sites** equally distributed across three climatic regions: **North (5)**, **High Plateaux (5)**, and **Sahara (5)**, totaling **`54,795` site-days** and **`328,770` raw variable observations**.

Key findings from our audit and preprocessing pipeline:
* **Original NASA POWER completeness:** `0` missing values (`-999`) and `0` missing calendar dates were found in the original downloads because NASA POWER provides continuous gridded satellite/reanalysis products rather than ground-station logs.
* **Controlled cleaning validation:** To verify our Week 3 missing-value pipeline end-to-end, a separate removable script (`inject_missing_values.py`) injected **`329` artificial `-999` entries** globally across the dataset (`329 / 328,770 = 0.001001`, i.e., `1/1000`). Time-based linear interpolation (`limit=3, limit_area="inside"`) resolved **100%** of injected gaps (`0` remaining `NaN`s).
* **Clear-sky & regional patterns:** Mean daily GHI increases strongly from North (`5.010 kWh/m²/day`) and High Plateaux (`5.058 kWh/m²/day`) to the Sahara (`5.930 kWh/m²/day`), while day-to-day variability and cloud attenuation ($K_c$) are substantially higher in northern sites.
* **Spatial resolution artifact detected:** Béjaïa and Sétif share the exact same NASA POWER radiation grid cell (`3,653/3,653` identical daily GHI values) while differing in finer-grid meteorological variables (`T2M`, `RH2M`, `WS2M`).
* **Leak-free chronological split:** For each site (`3,646` supervised samples after lag window construction), data are split strictly in time into **Train (`2,185` days: 2015–2020)**, **Validation (`730` days: 2021–2022)**, and **Frozen Test (`731` days: 2023–2024)**.

---

## 2. Data Acquisition & Inventory (Week 2)

### 2.1 Source, API Configuration & Citation
* **Primary Source:** NASA POWER (Prediction Of Worldwide Energy Resources) REST API — `https://power.larc.nasa.gov/api/temporal`
  * `/daily/point` for 10-year daily time series (`20150101`–`20241231`)
  * `/climatology/point` for long-term monthly GHI averages (`JAN`–`DEC`)
* **Community:** `RE` (Renewable Energy), which provides solar radiation in $\text{kWh/m}^2/\text{day}$.
* **Citation & Terms:** *Data obtained from the NASA Langley Research Center (LaRC) POWER Project funded through the NASA Earth Science/Applied Science Program.* Open-access public data; PVGIS is reserved solely for optional external comparison so that modeling uses one consistent source.

### 2.2 Selected Variables
| Variable Code | Full Name | Unit | Physical Role & Usage |
| :--- | :--- | :--- | :--- |
| **`ALLSKY_SFC_SW_DWN`** | All-Sky Surface Shortwave Downward Irradiance (GHI) | $\text{kWh/m}^2/\text{day}$ | **Target variable** (`t+1` GHI) & historical lag features (`lag1`–`lag7`, 7-day rolling mean/std). |
| **`CLRSKY_SFC_SW_DWN`** | Clear-Sky Surface Shortwave Downward Irradiance | $\text{kWh/m}^2/\text{day}$ | Reference cloud-free irradiance; used to compute Clear-Sky Index $K_c$ and Clear-Sky Persistence baseline. |
| **`ALLSKY_KT`** | All-Sky Insolation Clearness Index ($K_t$) | Dimensionless ($0$–$1$) | Ratio of ground GHI to top-of-atmosphere radiation; measures sky clarity (`kt_today`). |
| **`T2M`** | Temperature at 2 Meters | $^\circ\text{C}$ | Daily mean near-surface air temperature (`t2m_today`). |
| **`RH2M`** | Relative Humidity at 2 Meters | $\%$ | Daily mean relative humidity (`rh2m_today`), capturing coastal moisture and cloud propensity. |
| **`WS2M`** | Wind Speed at 2 Meters | $\text{m/s}$ | Daily mean wind speed (`ws2m_today`), capturing synoptic weather transitions and dust transport. |

### 2.3 Selected Primary Sites (15) & Backup List (6)
The primary sites span latitudes `22.79°N` (Tamanrasset) to `36.90°N` (Annaba) and longitudes `-2.22°E` (Béchar) to `7.77°E` (Annaba):

| Region | Site | Wilaya | Latitude (°N) | Longitude (°E) |
| :--- | :--- | :--- | :---: | :---: |
| **North** | Alger | Alger | 36.75 | 3.06 |
| **North** | Oran | Oran | 35.70 | -0.63 |
| **North** | Annaba | Annaba | 36.90 | 7.77 |
| **North** | Béjaïa | Béjaïa | 36.75 | 5.08 |
| **North** | Tlemcen | Tlemcen | 34.88 | -1.32 |
| **High Plateaux** | Sétif | Sétif | 36.19 | 5.41 |
| **High Plateaux** | Constantine | Constantine | 36.37 | 6.61 |
| **High Plateaux** | Batna | Batna | 35.56 | 6.17 |
| **High Plateaux** | Djelfa | Djelfa | 34.67 | 3.26 |
| **High Plateaux** | Tiaret | Tiaret | 35.37 | 1.32 |
| **Sahara** | Biskra | Biskra | 34.85 | 5.73 |
| **Sahara** | Ghardaïa | Ghardaïa | 32.49 | 3.67 |
| **Sahara** | Béchar | Béchar | 31.62 | -2.22 |
| **Sahara** | Adrar | Adrar | 27.87 | -0.29 |
| **Sahara** | Tamanrasset | Tamanrasset | 22.79 | 5.52 |

*Documented backup sites (`rapport/backup_sites.csv`):* Skikda, Mostaganem (North); M'Sila, El Bayadh (High Plateaux); Ouargla, In Salah (Sahara).

---

## 3. Data Storage, Missing-Value Audit & Cleaning Pipeline (Week 3)

### 3.1 Immutable Raw Storage vs. Cleaned Outputs
To guarantee reproducibility and prevent destructive edits:
1. **`project_outputs/data/raw_original/`:** Untouched NASA POWER CSV downloads (`{slug}_raw.csv`).
2. **`project_outputs/data/raw/`:** Working raw files containing the temporary artificial `-999` values for pipeline verification.
3. **`project_outputs/data/clean/`:** Cleaned daily CSVs (`{slug}_clean.csv`, including derived `Kc`) plus `climatologie_villes.csv`.

### 3.2 Missing-Value Findings & Temporary `1/1000` Validation
* **Real NASA POWER audit:** Across all `15 × 3,653 × 6 = 328,770` cells in `raw_original/`, **0 missing values (`-999`)** and **0 skipped calendar dates** occurred. Because NASA POWER blends satellite radiation products and atmospheric reanalysis onto a continuous global grid, completed historical years (`2015–2024`) contain no sensor outages.
* **Artificial missing-value test (`inject_missing_values.py`):** To exercise and verify the cleaning pipeline under realistic missingness, `329` cells (`329 / 328,770 = 0.001001`) were replaced with `-999` globally across the pooled dataset (`seed = 42`, interior dates only) rather than per wilaya.

| Site | Region | Days | Injected `-999` Total | GHI | CLRSKY | KT | T2M | RH2M | WS2M | Max Gap (days) | Remaining `NaN` After Clean |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Alger | North | 3653 | 27 | 6 | 5 | 3 | 7 | 3 | 3 | 1 | 0 |
| Oran | North | 3653 | 26 | 5 | 4 | 1 | 9 | 3 | 4 | 1 | 0 |
| Annaba | North | 3653 | 24 | 5 | 5 | 4 | 3 | 4 | 3 | 1 | 0 |
| Béjaïa | North | 3653 | 15 | 3 | 0 | 1 | 4 | 5 | 2 | 1 | 0 |
| Tlemcen | North | 3653 | 17 | 1 | 1 | 5 | 2 | 3 | 5 | 1 | 0 |
| Sétif | High Plateaux | 3653 | 30 | 3 | 3 | 7 | 4 | 8 | 5 | 1 | 0 |
| Constantine | High Plateaux | 3653 | 22 | 8 | 2 | 3 | 1 | 3 | 5 | 1 | 0 |
| Batna | High Plateaux | 3653 | 15 | 3 | 3 | 3 | 2 | 2 | 2 | 1 | 0 |
| Djelfa | High Plateaux | 3653 | 23 | 6 | 3 | 1 | 4 | 5 | 4 | 2 | 0 |
| Tiaret | High Plateaux | 3653 | 13 | 3 | 4 | 0 | 3 | 2 | 1 | 1 | 0 |
| Biskra | Sahara | 3653 | 33 | 11 | 3 | 8 | 3 | 5 | 3 | 1 | 0 |
| Ghardaïa | Sahara | 3653 | 22 | 4 | 4 | 4 | 3 | 4 | 3 | 1 | 0 |
| Béchar | Sahara | 3653 | 26 | 4 | 5 | 6 | 5 | 6 | 0 | 1 | 0 |
| Adrar | Sahara | 3653 | 15 | 1 | 2 | 3 | 1 | 2 | 6 | 1 | 0 |
| Tamanrasset | Sahara | 3653 | 21 | 4 | 2 | 4 | 7 | 1 | 3 | 1 | 0 |
| **Total** | **All 15 Sites** | **54,795** | **329** | **67** | **46** | **53** | **58** | **56** | **49** | **2** | **0** |

### 3.3 Cleaning & Preprocessing Rules
1. **Sentinel conversion & date alignment:** All `-999` / `-999.0` values are converted to `NaN`, and every site is reindexed to the complete `3,653`-day calendar (`2015-01-01` to `2024-12-31`, including leap years 2016, 2020, and 2024) so lag shifts remain strictly aligned to calendar days.
2. **Short-gap interpolation (`method="time", limit=3, limit_area="inside"`):**
   * Draws a linear time-weighted segment between valid neighboring days. For an isolated 1-day gap at day $t$, this equals the arithmetic mean $\frac{1}{2}(y_{t-1} + y_{t+1})$.
   * Capped at `limit=3` consecutive days so extended outages would not be fabricated (here `max_gap <= 2` across all sites, yielding `0` unresolved `NaN`s).
   * `limit_area="inside"` forbids boundary extrapolation.
3. **Physical domain clipping:** Enforces `ALLSKY_SFC_SW_DWN >= 0`, `CLRSKY_SFC_SW_DWN >= 0`, `ALLSKY_KT` $\in [0, 1]$, `RH2M` $\in [0, 100]$, and `WS2M >= 0`.
4. **Clear-sky index ($K_c$) derivation:** Computed as `ALLSKY_SFC_SW_DWN / CLRSKY_SFC_SW_DWN` only when `CLRSKY_SFC_SW_DWN > 0.1` (otherwise `NaN`) and clipped to `[0.0, 1.2]` to prevent numerical division spikes.

---

## 4. Exploratory Data Analysis (Week 4)

### 4.1 Per-Site and Regional Statistics (2015–2024)
| Site | Region | Lat (°N) | Mean GHI | Std GHI | Min–Max GHI | Mean Clear-Sky | Mean $K_c$ | Mean $K_t$ | Mean Temp (°C) | Mean RH (%) | Mean Wind (m/s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Annaba | North | 36.90 | 4.824 | 2.154 | 0.36–8.77 | 5.753 | 0.818 | 0.574 | 19.73 | 70.9 | 3.37 |
| Béjaïa | North | 36.75 | 4.834 | 2.133 | 0.43–8.81 | 5.790 | 0.816 | 0.576 | 19.96 | 72.1 | 3.64 |
| Alger | North | 36.75 | 4.923 | 2.150 | 0.45–8.88 | 5.768 | 0.834 | 0.587 | 19.67 | 73.8 | 4.03 |
| Oran | North | 35.70 | 5.091 | 1.993 | 0.64–8.88 | 5.817 | 0.863 | 0.606 | 19.42 | 62.8 | 2.95 |
| Tlemcen | North | 34.88 | 5.376 | 2.002 | 0.56–9.06 | 6.095 | 0.872 | 0.635 | 18.37 | 57.9 | 2.93 |
| Sétif | High Plateaux | 36.19 | 4.834 | 2.133 | 0.43–8.81 | 5.790 | 0.816 | 0.576 | 15.12 | 62.9 | 2.64 |
| Constantine | High Plateaux | 36.37 | 4.860 | 2.140 | 0.41–8.83 | 5.773 | 0.823 | 0.579 | 17.43 | 64.6 | 2.36 |
| Batna | High Plateaux | 35.56 | 5.058 | 1.988 | 0.88–8.97 | 5.922 | 0.842 | 0.602 | 14.44 | 58.8 | 2.13 |
| Tiaret | High Plateaux | 35.37 | 5.090 | 2.099 | 0.58–8.96 | 5.927 | 0.842 | 0.603 | 17.51 | 56.6 | 2.74 |
| Djelfa | High Plateaux | 34.67 | 5.446 | 1.945 | 0.85–9.02 | 6.095 | 0.885 | 0.644 | 16.47 | 50.4 | 3.29 |
| Biskra | Sahara | 34.85 | 5.517 | 1.909 | 0.72–8.87 | 5.955 | 0.919 | 0.653 | 20.77 | 44.1 | 2.66 |
| Ghardaïa | Sahara | 32.49 | 5.803 | 1.770 | 1.27–9.00 | 6.158 | 0.938 | 0.676 | 21.30 | 37.1 | 3.06 |
| Béchar | Sahara | 31.62 | 5.871 | 1.698 | 0.99–8.95 | 6.265 | 0.934 | 0.679 | 21.98 | 33.1 | 2.90 |
| Adrar | Sahara | 27.87 | 6.068 | 1.539 | 1.35–8.73 | 6.330 | 0.956 | 0.676 | 26.04 | 23.4 | 3.31 |
| Tamanrasset | Sahara | 22.79 | 6.390 | 1.249 | 1.20–8.74 | 6.810 | 0.937 | 0.690 | 20.10 | 24.6 | 3.09 |

**Regional Averages:**
* **North:** Mean GHI = `5.010` ($\sigma = 2.086$), $K_c = 0.841$, $K_t = 0.596$, $T_{2m} = 19.43^\circ\text{C}$, $\text{RH}_{2m} = 67.5\%$
* **High Plateaux:** Mean GHI = `5.058` ($\sigma = 2.061$), $K_c = 0.842$, $K_t = 0.601$, $T_{2m} = 16.19^\circ\text{C}$, $\text{RH}_{2m} = 58.6\%$
* **Sahara:** Mean GHI = `5.930` ($\sigma = 1.633$), $K_c = 0.937$, $K_t = 0.675$, $T_{2m} = 22.04^\circ\text{C}$, $\text{RH}_{2m} = 32.5\%$

### 4.2 Visual Patterns
![Latitude gradient and seasonal GHI profiles](file:///c:/Users/MASSIVE/Desktop/3RD%20YEAR£/DataMining/Project%20Imp/rapport/figures/report_fig1_latitude_and_seasons.png)

![Missing value distribution and clear-sky index by region](file:///c:/Users/MASSIVE/Desktop/3RD%20YEAR£/DataMining/Project%20Imp/rapport/figures/report_fig2_missing_and_kc.png)

* **Latitude & Solar Resource Gradient:** Moving southward from Annaba (`36.90°N`, `4.824 kWh/m²/day`) to Tamanrasset (`22.79°N`, `6.390 kWh/m²/day`) raises mean daily GHI by ~`32%`.
* **Seasonality & Cloud Regime:** Summer peaks exceed `7.5 kWh/m²/day` across all regions, whereas winter values diverge sharply (`~2.5 kWh/m²/day` in the North/High Plateaux vs. `~3.7–4.1 kWh/m²/day` in the Sahara). Furthermore, $K_c$ boxplots confirm that Sahara skies remain predominantly clear (median $K_c \approx 0.98$, tight interquartile range), while the North and High Plateaux show a long downward tail ($K_c$ dropping toward `0.41`) driven by winter/spring frontal cloud cover.

---

## 5. Feature Engineering & Chronological Split (Week 4)

### 5.1 Leak-Free Supervised Formulation
At each forecast issue day $t$, the target is **tomorrow's GHI** (`y_true` $= \text{GHI}_{t+1}$). All `17` ML predictors use only information available on or before day $t$, plus the deterministic calendar position of day $t+1$:
* **Seasonality (2):** `target_doy_sin`, `target_doy_cos` (sine/cosine of `target_date.dayofyear`)
* **GHI Lags (7):** `ghi_lag1` ($= \text{GHI}_t$, today) through `ghi_lag7` ($= \text{GHI}_{t-6}$)
* **7-Day Rolling Stats (2):** `ghi_roll7_mean`, `ghi_roll7_std` over $[t-6, t]$
* **Today's Sky & Weather (6):** `kc_today`, `kt_today`, `clrsky_today`, `t2m_today`, `rh2m_today`, `ws2m_today`

*(Note: `clrsky_tomorrow_baseline_only` is retained strictly for the Week 5 Clear-Sky Persistence baseline and excluded from `FEATURE_COLS`.)*

### 5.2 Chronological Split (Test Set Frozen)
Because the initial 6 days (`2015-01-01`–`2015-01-06`) establish the 7-day rolling window and the final day (`2024-12-31`) lacks a `t+1` target, each site yields **`3,646` supervised examples** partitioned strictly in time:

| Split | Target Date Window | Samples per Site | Total Across 15 Sites | Status |
| :--- | :--- | :---: | :---: | :--- |
| **Train** | `2015-01-08` → `2020-12-31` | 2,185 | 32,775 | Used to fit models & climatology |
| **Validation** | `2021-01-01` → `2022-12-31` | 730 | 10,950 | Used for Weeks 5–8 baselines & tuning |
| **Test (Frozen)** | `2023-01-01` → `2024-12-31` | 731 | 10,965 | **Locked until Week 9** |

Automated assertions verify `train.max() < val.min()` and `val.max() < test_frozen.min()`, guaranteeing zero temporal leakage.

---

## 6. Known Limitations & Next Steps
1. **Satellite/Reanalysis Resolution & Grid Overlap:** NASA POWER provides gridded model/satellite estimates rather than local ground pyranometer measurements; micro-scale fog, terrain shading, and localized dust storms may be smoothed. Notably, **Béjaïa and Sétif fall within the same $1^\circ \times 1^\circ$ CERES radiation grid cell** (`3,653/3,653` identical `ALLSKY_SFC_SW_DWN` rows, while `T2M` differs on `3,650/3,653` days via finer MERRA-2 resolution). Before Week 9 clustering, consider either documenting this explicitly or replacing one of the two with a backup site (e.g., **M'Sila** or **El Bayadh**).
2. **Temporary Missing-Value Injection Cleanup:** Before final Week 11–12 delivery, restore the untouched original downloads (`python inject_missing_values.py --restore`) and remove `inject_missing_values.py` and the temporary notebook cell, or clearly document the `1/1000` validation test if kept as a pipeline stress test.
3. **Next (Weeks 5–6 Analysis):** Compare Validation (`2021–2022`) MAE, RMSE, and Skill Score across Persistence, Clear-Sky Persistence, Climatology, Random Forest, and Gradient Boosting.
