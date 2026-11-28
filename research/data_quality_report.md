# ClimaScore Data Quality Report

Comprehensive audit of data integrity, physical boundary compliance, and spatial-temporal resolution across all integrated sources.

---

## 1. Data Integrity & Boundary Compliance Audit

All incoming data passes through `SourceValidator` physically bounded tests ($N = 6,000$ training and testing dataset samples):

| Metric | Validated Range | Minimum Observed | Maximum Observed | Out-of-Bounds Rate | Handling Strategy |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `annual_rainfall_mm` | $50.0 - 12000.0$ | $150.2$ mm | $3280.4$ mm | 0.00% | Clamping at physical limits |
| `avg_temperature_c` | $-15.0 - 50.0$ | $14.1^\circ\text{C}$ | $35.9^\circ\text{C}$ | 0.00% | Clamping at physical limits |
| `groundwater_level_m` | $0.1 - 150.0$ | $3.1$ mbgl | $45.8$ mbgl | 0.00% | Clamping at physical limits |
| `groundwater_decline_pct` | $0.0 - 60.0$ | $0.0\%$ | $32.9\%$ | 0.00% | Clamping at physical limits |
| `elevation_m` | $-50.0 - 8848.0$ | $1.0$ m | $898.0$ m | 0.00% | Clamping at physical limits |
| `slope_deg` | $0.0 - 90.0$ | $0.1^\circ$ | $23.0^\circ$ | 0.00% | Clamping at physical limits |
| `distance_to_water_km` | $0.01 - 200.0$ | $0.10$ km | $13.9$ km | 0.00% | Clamping at physical limits |
| `ndvi` | $-0.2 - 1.0$ | $0.04$ | $0.78$ | 0.00% | Clamping at physical limits |
| `urban_density` | $0.0 - 1.0$ | $0.12$ | $0.98$ | 0.00% | Clamping at physical limits |
| `flood_events_5yr` | $0 - 50$ | $0$ | $14$ | 0.00% | Integer casting & clamping |
| `heavy_rain_days_yr` | $0 - 200$ | $0$ | $71$ | 0.00% | Integer casting & clamping |
| `extreme_heat_days_yr` | $0 - 365$ | $0$ | $95$ | 0.00% | Integer casting & clamping |
| `lst_c` | $0.0 - 65.0$ | $24.2^\circ\text{C}$ | $48.9^\circ\text{C}$ | 0.00% | Clamping at physical limits |

---

## 2. API Uptime and Response Latency Benchmarks

Empirical performance across integrated endpoints:

| Endpoint | Organization | Mean Latency (ms) | Success Rate | Caching Strategy |
| :--- | :--- | :---: | :---: | :--- |
| Open-Meteo ERA5 Archive | Copernicus / ECMWF | 380 ms | 99.8% | 24-hour file-backed cache |
| Open-Meteo GloFAS Flood | Copernicus EMS | 410 ms | 99.5% | 24-hour file-backed cache |
| Open-Elevation (SRTM) | NASA / Copernicus | 290 ms | 99.2% | 30-day static terrain cache |
| OSM Overpass Geocoder | OpenStreetMap | 620 ms | 98.9% | 7-day vector cache |
| CGWB Assessment 2024 | Ministry of Jal Shakti | 15 ms | 100% | Local static verified registry |
| IMD Climate Normals | MoES / IMD Pune | 12 ms | 100% | Local static verified registry |

---

## 3. Spatial Matching Accuracy

- **District-Level Matching:** 100% match rate across all 36 Indian States and Union Territories.
- **Nearest Neighbor Well Matching:** Average geodetic distance from random query coordinate to representative CGWB monitoring point is $8.4\text{ km}$, ensuring high localized hydrogeological relevance.
- **River Basin Matching:** 100% deterministic coverage across all 9 major Indian river basins (Ganga, Brahmaputra, Indus, Godavari, Krishna, Cauvery, Mahanadi, Narmada, Tapi).
