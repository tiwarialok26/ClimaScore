# ClimaScore Data Dictionary

This document defines all input, derived, engineered, and output variables used in the ClimaScore Climate Risk Intelligence Engine.

---

## 1. Primary Feature Set (13 Core Numerical Features)

| Feature Name | Physical Unit | Data Type | Permissible Range | Physical Meaning | Primary Government / Real Source |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `annual_rainfall_mm` | mm/year | Float | $50.0 - 12000.0$ | Total average annual precipitation | Open-Meteo ERA5 Reanalysis / IMD Climate Normals |
| `avg_temperature_c` | °C | Float | $-15.0 - 50.0$ | Mean 2-meter air temperature | Open-Meteo ERA5 / IMD Station Observations |
| `groundwater_level_m` | meters below ground level (mbgl) | Float | $0.1 - 150.0$ | Depth to water table | CGWB Dynamic Assessment 2024 / ERA5-Land Soil Moisture Proxy |
| `groundwater_decline_pct` | % / year | Float | $0.0 - 60.0$ | Annualized groundwater depletion rate | CGWB Decadal Well Observations (2014–2024) |
| `elevation_m` | meters | Float | $-50.0 - 8848.0$ | Terrain elevation above mean sea level | Open-Elevation (SRTM 30m) / ISRO CartoDEM v3 R1 |
| `slope_deg` | degrees | Float | $0.0 - 90.0$ | Topographical slope inclination | Calculated from DEM elevation grid via Horn's method |
| `distance_to_water_km` | kilometers | Float | $0.01 - 200.0$ | Geodesic distance to nearest river, lake, or reservoir | OpenStreetMap Overpass API (Waterway/Natural tags) |
| `ndvi` | dimensionless | Float | $-0.2 - 1.0$ | Normalized Difference Vegetation Index | MODIS (MOD13Q1) / Climate-calibrated empirical proxy |
| `urban_density` | dimensionless | Float | $0.0 - 1.0$ | Ratio of impervious built-up area to total land area | OpenStreetMap Building Footprints density within 2km radius |
| `flood_events_5yr` | integer count | Integer | $0 - 50$ | Significant flood inundation events in past 5 years | NRSC Flood Hazard Atlas / GloFAS extreme precipitation events |
| `heavy_rain_days_yr` | days/year | Integer | $0 - 200$ | Days with 24h precipitation $> 64.5\text{ mm}$ (IMD definition) | Open-Meteo ERA5 daily precipitation count |
| `extreme_heat_days_yr` | days/year | Integer | $0 - 365$ | Days with $T_{\text{max}} > 40^\circ\text{C}$ (IMD Heatwave baseline) | Open-Meteo ERA5 daily max temperature / IMD AWS stations |
| `lst_c` | °C | Float | $0.0 - 65.0$ | Land Surface Temperature | Landsat-8/9 TIRS / ERA5 95th percentile thermal proxy |

---

## 2. Risk Dimension Scores (0–100 Scale)

| Score Identifier | Physical Unit | Calculation Approach | Key Contributing Drivers |
| :--- | :---: | :--- | :--- |
| `flood_risk` | 0–100 score | Hydrological exposure index | High rainfall, extreme rain days, river proximity, flat/low terrain ($<10\text{m}$) |
| `water_stress` | 0–100 score | Hydrogeological deficit index | Deep water table ($>20\text{m}$), annual depletion rate, rainfall deficit, CGWB Over-Exploited status |
| `heat_risk` | 0–100 score | Thermal exposure index | Average temperature $>28^\circ\text{C}$, heatwave days, urban heat island density, low vegetative canopy |
| `terrain_risk` | 0–100 score | Topographical vulnerability index | Low coastal elevation ($<10\text{m}$), drainage pooling flat lands ($<0.5^\circ$), steep slopes ($>15^\circ$) |
| `overall_score` (ClimaScore) | 0–100 composite | Weighted multi-hazard formulation fused with RidgeCV meta-regressor | $0.35 \times \text{Flood} + 0.25 \times \text{Water} + 0.25 \times \text{Heat} + 0.15 \times \text{Terrain}$ |

---

## 3. Qualitative Risk Categories

| Score Interval | Risk Category | Risk Category (Hindi) | Action Level |
| :---: | :---: | :---: | :--- |
| $0 - 25$ | **Low** | कम जोखिम | Standard monitoring, low climate vulnerability |
| $26 - 50$ | **Moderate** | मध्यम जोखिम | Moderate exposure; assess seasonal drainage & seasonal water conservation |
| $51 - 75$ | **High** | उच्च जोखिम | Significant risk; mitigation required for floodproofing and thermal insulation |
| $76 - 100$ | **Very High** | बहुत उच्च जोखिम | Severe climate vulnerability; requires institutional mitigation and structural safeguards |
