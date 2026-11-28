# ClimaScore Data Preprocessing Methodology

This document outlines the end-to-end data processing, feature transformation, validation, and calibration pipelines employed in the ClimaScore Real Climate Data Engine.

---

## 1. Multi-Tier Data Architecture

```
[ External APIs & Portals ]
      │ (IMD, CGWB, NRSC, Open-Meteo, Open-Elevation, OSM)
      ▼
┌────────────────────────────────────────────────────────┐
│ TIER 1: RAW DATA LAYER (backend/data/raw/)             │
│ - Immutable JSON payloads & CSV files                  │
│ - Raw retrieval timestamps & HTTP response headers     │
│ - Zero modification or synthetic imputation            │
└─────────────────────────┬──────────────────────────────┘
                          │ (Validation, cleaning, unit standardization)
                          ▼
┌────────────────────────────────────────────────────────┐
│ TIER 2: PROCESSED DATA LAYER (backend/data/processed/) │
│ - Physical limit validation & coordinate range checks  │
│ - Temporal aggregation (daily -> annual, 5-yr counts)   │
│ - Deduplicated station metrics & basin alignments      │
└─────────────────────────┬──────────────────────────────┘
                          │ (Feature extraction & normalization)
                          ▼
┌────────────────────────────────────────────────────────┐
│ TIER 3: MODEL-READY FEATURES (13 standard dimensions)  │
│ - Standardized StandardScaler z-scores (for LR)        │
│ - Unscaled physical units (for Tree/Boosting Ensembles)│
│ - Input to Stacking Meta-Learner & Hybrid Engine       │
└────────────────────────────────────────────────────────┘
```

---

## 2. Missing-Value and Fallback Protocols

1. **Station Outages / Timeout Handling:**
   - If an external government API experiences latency exceeding 25 seconds or fails with HTTP 5xx errors, the `RetryManager` attempts up to 3 retries with exponential backoff and randomized jitter ($\pm 20\%$).
   - If retries fail, the system falls back to the local, verified physical climate normal database (`IMD Pune 1981–2024 Climate Normals` and `CGWB Dynamic Assessment 2024`).
   - The response status explicitly tags data as `live`, `cached`, or `fallback` for complete audit transparency.

2. **Zero-Imputation Prohibitions:**
   - Missing observations are never arbitrarily replaced with zero where zero represents an extreme condition (e.g., zero rainfall or zero temperature).
   - Missing groundwater levels are calculated via the verified ERA5-Land deep soil moisture relationship or CGWB regional assessment unit baselines.

---

## 3. Topographical Feature Derivation

- **Slope and Aspect Derivation:**
  Elevation grids ($3 \times 3$ matrix, 30m spacing) extracted from CartoDEM or SRTM are processed using Horn's algorithm:
  $$\frac{\partial z}{\partial x} = \frac{(z_{nw} + 2z_w + z_{sw}) - (z_{ne} + 2z_e + z_{se})}{8 \Delta x}$$
  $$\frac{\partial z}{\partial y} = \frac{(z_{sw} + 2z_s + z_{se}) - (z_{nw} + 2z_n + z_{ne})}{8 \Delta y}$$
  $$\text{Slope}^\circ = \arctan\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2}\right) \times \frac{180}{\pi}$$

- **Urban Density Estimation:**
  Using the OpenStreetMap Overpass API, building footprints within a 2000-meter geodesic radius are counted. Density is normalized using an empirical sigmoid scaling function:
  $$\text{Density}_{\text{urban}} = \min\left(0.95, \max\left(0.05, \frac{N_{\text{buildings}}}{\pi \cdot r^2 \cdot 500}\right)\right)$$

---

## 4. Time-Series Windowing for LSTM Deep Learning

To train the LSTM recurrent forecaster without future information leakage:
- Sequential sliding window of size $T = 3$ years:
  $$X_t = [x_{t-2}, x_{t-1}, x_t] \quad \longrightarrow \quad \hat{y}_{t+1} = [\text{Rainfall}_{t+1}, \text{Temp}_{t+1}, \text{Groundwater}_{t+1}]$$
- Strict chronological train/validation split (80% historical training, 20% future validation).
- Min-Max scaling fitted strictly on training partition to prevent lookahead bias.
