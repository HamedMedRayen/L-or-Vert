# Water Stress & Olive Yield Analysis — Mediterranean Basin (1990–2023)

> Investigating how spring temperature and precipitation deficits have affected olive yields in Tunisia, Spain, Greece, and Italy over the past three decades.

---

## Overview

This project combines **ERA5-Land climate reanalysis data** (European Centre for Medium-Range Weather Forecasts) with **FAOSTAT agricultural statistics** to quantify the relationship between spring hydroclimatic conditions and olive oil yields across four major Mediterranean producing countries.

The analysis spans 34 years (1990–2023) and covers five analytical chapters — from long-term trend decomposition through to extreme-event attribution — culminating in a fully interactive Dash dashboard.

---

## Research Question

> *To what extent have spring temperature increases and precipitation deficits degraded olive yields in Tunisia, Spain, Greece, and Italy since 1990?*

**Key finding:** Spring precipitation is the primary determinant of yield variability (r > 0.6, p < 0.001 for Tunisia). A warming trend of +0.3–0.5 °C per decade compounds this effect, with rainfed systems (Tunisia) being far more vulnerable than irrigated ones (Spain).

---



## Data Sources

| Source | Variables | Temporal resolution | Coverage |
|---|---|---|---|
| ERA5-Land (Copernicus CDS) | 2 m temperature, total precipitation, volumetric soil water layer 1 | Daily → aggregated to monthly | 1990–2023, [30°N–47°N, 10°W–42°E] |
| FAOSTAT (FAO) | Olive production (tonnes), yield (kg/ha) | Annual | Tunisia, Spain, Greece, Italy |

**ERA5 processing pipeline:** Daily values are downloaded via the CDS API (`monthly_averaged_reanalysis` product type) and aggregated to monthly means (temperature, soil moisture) and monthly sums (precipitation). Spring aggregates (March–May) are then computed per country and year before merging with FAO data.

---

## Data Pipeline

The raw climate data goes through two sequential scripts before it is ready for analysis.

```
[CDS API]
    |
    v
data.py  ──────────────────────────────────────────────────────────────────────
    Downloads ERA5-Land monthly reanalysis as a single NetCDF file
    era5_combined_1990_2023.nc  (all variables, full Mediterranean bounding box)
    |
    v
dataselector.py  ──────────────────────────────────────────────────────────────
    Clips each country bounding box, computes spatial mean,
    converts units, adds season labels
    era5_by_country_monthly.csv  (one row per country × month × year)
    |
    v
app.py / 02_analyse_avancee.ipynb  ────────────────────────────────────────────
    Merges with FAOSTAT, aggregates spring window (Mar–May),
    runs all statistical analyses and visualisations
```

### Step 1 — Download: `data.py`

The script calls the **Copernicus Climate Data Store (CDS) API** via `cdsapi` and downloads three variables for the full Mediterranean bounding box in a single request:

| Parameter | Value |
|---|---|
| Dataset | `reanalysis-era5-land-monthly-means` |
| Product type | `monthly_averaged_reanalysis` |
| Variables | `2m_temperature`, `total_precipitation`, `volumetric_soil_water_layer_1` |
| Period | 1990–2023 (all 12 months) |
| Bounding box | N 45° / W -20° / S -5° / E 55° |
| Output format | NetCDF (`.nc`) |

The resulting file `era5_combined_1990_2023.nc` contains gridded data at ERA5-Land's native ~9 km resolution for the entire domain, avoiding multiple separate downloads.

> **Setup required:** A `~/.cdsapirc` file with your CDS API key is needed before running this script. Register at [cds.climate.copernicus.eu](https://cds.climate.copernicus.eu/profile).

### Step 2 — Country extraction: `dataselector.py`

Once the NetCDF file is available, this script slices and aggregates the data into a country-level monthly CSV in five steps:

**1. Bounding-box selection**

Each country is defined by a latitude/longitude rectangle. The script uses `xarray`'s `.sel()` with `slice()` to clip the dataset to each box:

| Country | Latitude | Longitude |
|---|---|---|
| Tunisia | 30°N – 38°N | 7°E – 12°E |
| Spain | 36°N – 44°N | 10°W – 4°E |
| Greece | 35°N – 42°N | 20°E – 28°E |
| Italy | 36°N – 45°N | 6°E – 19°E |

> Note: bounding boxes are rectangular approximations. Coastal or mountainous grid cells near the borders are included in the spatial mean. This is a standard trade-off for country-level climate indices derived from gridded reanalysis.

**2. Spatial averaging**

All grid points within each box are averaged across the `latitude` and `longitude` dimensions (`xarray.mean(dim=['latitude', 'longitude'])`), producing a single time series per country per variable.

**3. Unit conversion**

ERA5-Land outputs raw SI units which are converted to analysis-friendly units:

| Variable | Raw unit | Converted unit | Formula |
|---|---|---|---|
| 2 m temperature (`t2m`) | Kelvin | Degrees Celsius | `t2m_celsius = t2m - 273.15` |
| Total precipitation (`tp`) | Metres | Millimetres | `tp_mm = tp * 1000` |
| Soil water layer 1 (`swvl1`) | m³/m³ | m³/m³ | no conversion needed |

> ERA5-Land monthly precipitation (`tp`) represents the **mean daily accumulation rate** for the month. In `app.py`, it is further multiplied by 30 to approximate the total monthly accumulation in mm.

**4. Season labelling**

A meteorological season column is added to every row:

| Months | Season |
|---|---|
| December, January, February | Hiver (Winter) |
| March, April, May | Printemps (Spring) |
| June, July, August | Ete (Summer) |
| September, October, November | Automne (Autumn) |

**5. Output**

The four country DataFrames are concatenated and saved to `era5_by_country_monthly.csv`. Each row represents one country × one month × one year, with columns: `valid_time`, `t2m`, `tp`, `swvl1`, `country`, `year`, `month`, `t2m_celsius`, `tp_mm`, `season`.

### Step 3 — Spring aggregation (in `app.py`)

The monthly CSV is filtered to spring months (March–May) and aggregated per `(country, year)`:

| Derived feature | Aggregation |
|---|---|
| `spring_temp_mean` | Mean of monthly mean temperatures |
| `spring_temp_max` | Maximum of monthly mean temperatures |
| `spring_precip_sum` | Sum of monthly precipitation totals |
| `spring_soil_mean` | Mean of monthly soil moisture values |
| `precip_anomaly` | Deviation from each country's long-run spring mean |

This spring-aggregated table is then merged with FAOSTAT yield data on `(country, year)` to form the final analysis dataset (`df`).

---

## Dashboard — `app.py`

Built with **Plotly Dash** and **Dash Bootstrap Components** (Cyborg theme). Launch with:

```bash
pip install dash dash-bootstrap-components plotly pandas numpy scipy
python app.py
# Open http://localhost:8050
```

### Chapters

| Chapter | Content | Key visualisation |
|---|---|---|
| 1 — Long-term trends | 30-year time series with 5-year smoothing and linear trend | Stacked area chart of total production |
| 2 — Seasonality | Monthly climatology and inter-annual variability | Calendar heatmap + monthly profile with uncertainty bands |
| 3 — Correlations | Pearson correlation matrix between climate and yield variables | Annotated heatmap (significance stars) |
| 4 — Direct impact | Spring climate × yield regressions with best/worst year annotation | Scatter plot with polynomial fit (degree 2) |
| 5 — Extremes & anomalies | Z-score drought detection, precipitation anomaly bars | Multi-country z-score heatmap (1990–2023) |

All charts are fully interactive: country and variable selectors update every panel in real time.

---

## Notebook — `02_analyse_avancee.ipynb`

Static counterpart to the dashboard, using **matplotlib** and **seaborn**. Designed for reproducible reporting. Each figure is saved to a PNG file (`adv_fig*.png`) and accompanied by an interpretation block.

```bash
pip install pandas numpy scipy matplotlib seaborn
jupyter notebook 02_analyse_avancee.ipynb
```

---

## Methods

### Spring aggregation

Spring (March–May) mean temperature, total precipitation, and mean soil moisture are extracted from monthly ERA5 data and merged with annual FAO yields on `(country, year)`.

### Trend analysis

Linear regression (SciPy `stats.linregress`) and 5-year uniform moving average (`scipy.ndimage.uniform_filter1d`) are applied to all time series.

### Correlation

Pearson correlation with two-tailed p-values. Significance levels: * p < 0.05, ** p < 0.01, *** p < 0.001.

### Regression

Degree-2 polynomial regression is fitted between each spring climate variable and yield. R² is computed from residuals. Best and worst years are annotated directly on the scatter plot.

### Anomaly detection

Z-scores are computed per country relative to the 1990–2023 climatological mean. Extreme drought years are defined as z < -2.

---

## Key Results

- **Tunisia** shows the strongest precipitation–yield coupling (r > 0.6***) and the highest inter-annual variability. Years 2001 and 2014 stand out as critical drought events.
- **Spain** demonstrates partial resilience due to widespread irrigation, with weaker climate–yield correlations.
- **Greece** occupies an intermediate position — moderately sensitive to spring droughts.
- **Italy** exhibits a marked north–south gradient: the southern regions (Puglia, Sicily) are the most vulnerable, partly masked by national aggregation.
- A warming trend of **+0.3 to +0.5 °C per decade** is detectable across all four countries in the ERA5 data.

---

## Dependencies

```
# Data pipeline
cdsapi >= 0.6          # CDS API client (ERA5 download)
xarray >= 2023.1       # NetCDF handling and spatial slicing
netCDF4 >= 1.6         # NetCDF backend for xarray

# Analysis & visualisation
pandas >= 1.5
numpy >= 1.23
scipy >= 1.9
matplotlib >= 3.6
seaborn >= 0.12
plotly >= 5.14
dash >= 2.10
dash-bootstrap-components >= 1.4
```

---

## License

This project uses publicly available data:
- ERA5-Land: [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/) — free for research use under the CDS licence.
- FAOSTAT: [FAO](https://www.fao.org/faostat/) — open data, CC BY-NC-SA 3.0 IGO.

Code in this repository is released under the **MIT License**.
