# Central England Temperature: 367 years of warming in one dataset

An end-to-end analysis of the **Met Office Hadley Centre Central England Temperature (HadCET)** series, the longest instrumental temperature record in the world. Monthly means go back to **1659** and daily means to **1772**, with daily max/min from 1878. The project measures how fast England has warmed, whether warming has sped up, which seasons changed most, and what that means for frost, heat and the growing season.

Author: Anthony Adusei-Poku ([@anthony07-max](https://github.com/anthony07-max))

![Annual mean](charts/01_annual_mean.png)
![Warming stripes](charts/02_warming_stripes.png)

## Key findings
*(Complete years 1659-2025; baseline is the 1961-1990 WMO reference period, when the annual mean was 9.46°C. Figures regenerate from `data/processed/findings.json`.)*

1. **The ten warmest years on record have all happened since 2000.** The record is **2025 at 11.23°C**, ahead of 2022 (11.18) and 2023 (11.13). The last ten years averaged **10.80°C**, against 8.67°C in 1659-1700 (the "Little Ice Age").
2. **Warming has accelerated.** A linear trend with autocorrelation-robust (HAC) errors gives **+0.01°C per decade for 1659-1899** (not distinguishable from zero), **+0.11°C per decade for 1900-2025**, and **+0.32°C per decade since 1976** (95% CI 0.23 to 0.41). The 1996-2025 climate is **0.98°C warmer** than 1961-1990.
3. **Late winter and spring warmed most.** Comparing 1996-2025 with 1961-1990, February is up **1.59°C**, March 1.28°C and April 1.26°C; October and December are up the least (about 0.65°C).
4. **Warm days have nearly doubled and cold days halved.** Taking the 1961-1990 distribution of daily anomalies, **18.4%** of days in 1996-2025 were above the old 90th percentile (expected 10%), and only **4.9%** were below the old 10th percentile.
5. **Fewer frosts, more heat.** Frost days (daily min below 0°C) fell from **44.0 to 34.8 a year** and days of 25°C or more rose from **6.9 to 11.5 a year** (1961-1990 vs 1996-2025). The hottest CET day on record is **19 July 2022 at 37.3°C**.
6. **The growing season is about two weeks longer.** Using the Met Office thermal definition (5°C), the average season grew from **307 days (1961-1990) to 320 days (1996-2025)**, up from 287 days in 1772-1800.
7. **2026 is running warmest ever so far.** Provisional data for January to September 2026 average **12.83°C**, the warmest January-September in the record (previous best 2022, 12.04°C). If October to December are typical of the last ten years, 2026 would finish around **11.7°C**, which would beat 2025's record. This is a simple scenario, not a forecast.

| | |
|---|---|
| ![](charts/03_trend_rates.png) | ![](charts/05_frost_and_hot_days.png) |
| ![](charts/06_daily_distribution_shift.png) | ![](charts/07_growing_season.png) |

![Month by decade](charts/04_month_decade_heatmap.png)

## Method
- **Download** (`src/download.py`): fetches the official monthly and daily text files directly from the Met Office.
- **Clean** (`src/clean.py`): parses the fixed-width files, converts the `-99.9` missing marker to NaN, and flags incomplete years so annual statistics only use full years.
- **Analyse** (`src/analysis.py`):
  - anomalies against the 1961-1990 baseline and a LOWESS smoother for the long-run trend;
  - OLS trends per decade with Newey-West (HAC) standard errors, because one warm year tends to follow another;
  - month-by-decade anomaly heatmap;
  - daily anomalies against a smoothed 1961-1990 day-of-year climatology, then the share of days beyond the old 10th/90th percentiles;
  - frost days, days ≥25°C and ≥30°C from daily min/max;
  - thermal growing season: starts at the first run of 5+ days above 5°C, ends at the first run of 5+ days below 5°C after 1 July.
- **App** (`app/streamlit_app.py`): pick any month or the annual series, change the baseline and smoothing, and explore extremes and the growing season.

## Limitations
- CET represents a triangle of central England (roughly Lancashire, London and Bristol), not the whole UK.
- Values before 1772 (monthly) are reconstructed by Manley from mixed sources and are less certain; early values were often recorded to whole degrees.
- The Met Office adjusts for urban warming and station changes, but those adjustments carry their own uncertainty.
- The current year is **provisional** and can be revised.
- Linear trends summarise change; they are not a forecast. The 2026 figure is a what-if scenario.

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run_pipeline.sh                     # download, clean, analyse (about 10 seconds)
streamlit run app/streamlit_app.py    # interactive explorer
```
Raw files are not committed; the pipeline downloads them fresh, so results update as the Met Office adds new data.

## Data source and licence
- Met Office Hadley Centre, **HadCET v2.1.1.0 + provisional**: <https://www.metoffice.gov.uk/hadobs/hadcet/data/download.html>. Available under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/). Source: www.metoffice.gov.uk/hadobs.
- Parker, D.E., T.P. Legg and C.K. Folland (1992). A new daily Central England Temperature Series, 1772-1991. *Int. J. Clim.*, 12, 317-342.
- Legg, T. et al. (2025). [HadCET v2.1](https://rmets.onlinelibrary.wiley.com/doi/full/10.1002/gdj3.284), *Geoscience Data Journal*.
