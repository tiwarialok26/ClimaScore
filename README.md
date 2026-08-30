# ClimaScore 🌍
### Hyperlocal Climate Risk Score for Land & Property Decisions
**“Before you buy the land, know the climate risk.”**

---

## 1. Project Overview & Problem Statement

Climate change is accelerating extreme weather events, localized flash floods, groundwater depletion, and urban heat island effects across India. However, property buyers, real estate developers, and urban planners currently make decisions using fragmented, highly technical environmental data scattered across multiple institutional portals.

**ClimaScore** bridges this gap by transforming complex environmental and geospatial indicators into a single, transparent, and explainable **0–100 Climate Risk Score** for any Indian PIN code, address, coordinates, or map selection.

---

## 2. Key Features

- 🎯 **Hyperlocal Risk Scoring**: Generates an overall 0–100 risk score categorized into **Low (0–25)**, **Moderate (26–50)**, **High (51–75)**, and **Very High (76–100)**.
- 🌊 **Four Core Risk Dimensions**:
  - **Flood Risk**: Rainfall exposure, historical flood events, drainage indicators, and water proximity.
  - **Water Stress**: Groundwater depth, multi-year decline trends, and aquifer depletion.
  - **Heat Risk**: Extreme heat days, average temperatures, and urban surface heat.
  - **Terrain Risk**: Elevation vulnerabilities, slope gradients, and low-lying topography.
- 🗺️ **Interactive Geospatial Map**: Leaflet & OpenStreetMap integration with risk catchment buffer zones (3km direct impact + 12km catchment), interactive pins, dynamic popups, and layer toggles.
- 💡 **Explainable "Why this score?"**: Plain-language breakdowns showing primary positive and negative contributing factors.
- 📈 **Historical Climate Trends**: Interactive multi-year trend charts for annual rainfall, ambient temperature, groundwater depth, and composite risk progression.
- 📋 **Actionable Recommendations**: Tailored risk mitigation guidance based on computed factors.
- 🛡️ **Data Confidence & Transparency**: Complete confidence breakdown (completeness, freshness, spatial coverage) and clear labeling of data sources (Live, Cached, or Demo).
- ⚖️ **Location Comparison**: Side-by-side comparison of two locations with factor-by-factor deltas.
- 📄 **Printable Climate Report**: Formal, print-ready document with timestamped telemetry and standard legal disclaimers.
- 🇮🇳 **Regional Language Support**: Full, humanized Hindi (हिंदी) and English language toggle.
- 🚀 **Zero-Dependency Demo Mode**: Pre-seeded with 8 diverse Indian cities (Delhi, Mumbai, Bengaluru, Kanpur, Lucknow, Jaipur, Chennai, Kolkata) that work immediately without paid API keys.

---

## 3. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend Framework** | Next.js 16 (App Router) & React 19 | Server rendering, routing, responsive state management |
| **Styling & Design System** | Tailwind CSS v4 & Lucide Icons | Clean, high-contrast light theme with accessible risk tokens |
| **Data Visualization** | Recharts | Interactive Line, Bar, and Radar charts |
| **Geospatial Mapping** | Leaflet & OpenStreetMap / CartoDB | High-performance client-side interactive mapping |
| **Backend Framework** | Python 3.12 & FastAPI | High-performance asynchronous REST API |
| **Data Validation** | Pydantic v2 | Strict schema validation and serialization |
| **Geocoding** | OpenStreetMap Nominatim + Local Fallback | Rate-limited address resolution with offline cache |
| **Risk Computation** | Weighted Risk Engine (MVP) / XGBoost Ready | Deterministic environmental scoring formula |

---

## 4. Architecture & Data Flow

```mermaid
graph TD
    User([User Input: PIN / Address / Map Click]) --> Search[Geocoding Abstraction]
    Search -->|Demo / Cache| SeedDB[(Local Seed Database)]
    Search -->|Online Lookup| Nominatim[OSM Nominatim API]
    
    Search --> Coord[Resolved Coordinates]
    Coord --> DataEngine[Climate Data Provider Interface]
    
    DataEngine --> WeatherProv[Weather Provider: IMD Adapter / Demo]
    DataEngine --> WaterProv[Groundwater Provider: CGWB Adapter / Demo]
    DataEngine --> TerrainProv[Terrain & Elevation Provider: OSM / Demo]
    DataEngine --> SatProv[Satellite / Urban Heat Adapter / Demo]
    
    WeatherProv & WaterProv & TerrainProv & SatProv --> FeatureEng[Feature Engineering Pipeline]
    FeatureEng --> RiskEngine{Computation Engine}
    
    RiskEngine -->|Mode A: MVP| Weighted[Deterministic Weighted Formula]
    RiskEngine -->|Mode B: ML| XGB[XGBoost Gradient Boosted Trees]
    
    Weighted & XGB --> Result[Composite Score & Factor Breakdown]
    Result --> FrontendUI[Interactive Dashboard & Map]
    Result --> ReportGen[Print-Ready Formal Report]
```

### Risk Formula (Weighted Engine)
$$\text{Overall Risk} = 0.35 \times \text{Flood} + 0.25 \times \text{Water} + 0.25 \times \text{Heat} + 0.15 \times \text{Terrain}$$

---

## 5. Folder Structure

```
Climascore/
├── backend/
│   ├── app/
│   │   ├── api/                  # API routing modules
│   │   ├── data/                 # Seed locations and synthetic climate telemetry
│   │   │   └── seed_data.py
│   │   ├── models/               # Pydantic data schemas
│   │   │   └── schemas.py
│   │   ├── services/             # Core business logic
│   │   │   ├── climate_service.py # Orchestrator for analysis
│   │   │   ├── geocoder.py       # Geocoding abstraction
│   │   │   └── risk_engine.py    # Weighted risk formula & explainability
│   │   └── main.py               # FastAPI application entry point
│   ├── tests/
│   │   └── test_risk_engine.py   # Unit tests for scoring & edge cases
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Default backend environment configuration
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── globals.css           # Global typography & design system tokens
│   │   ├── layout.tsx            # Root layout with Inter font & Leaflet styles
│   │   └── page.tsx              # Single-Page Application (Hero, Search, Dashboard, Compare, Report)
│   ├── components/
│   │   └── MapComponent.tsx      # Client-side Leaflet map with custom pins & layers
│   ├── lib/
│   │   ├── api.ts                # Backend API client with graceful fallbacks
│   │   ├── i18n.ts               # Complete English & Hindi dictionary
│   │   ├── types.ts              # TypeScript interfaces
│   │   └── utils.ts              # Risk color mappers & formatting utilities
│   ├── package.json
│   └── tsconfig.json
└── README.md
```

---

## 6. Quickstart & Installation

### Prerequisites
- **Node.js**: v18.17+ or v20+
- **Python**: 3.10+ (tested on Python 3.12)

### Step 1: Clone or Navigate to Directory
```bash
cd c:/Users/Lenovo/Desktop/Climascore
```

### Step 2: Run Backend (FastAPI)
```bash
cd backend
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --port 8000 --host 127.0.0.1
```
*Backend will be running at `http://127.0.0.1:8000` (Swagger docs available at `http://127.0.0.1:8000/docs`).*

### Step 3: Run Frontend (Next.js)
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
*Frontend will be running at `http://localhost:3000`.*

---

## 7. Demo Locations (Zero-API Dependency)

The prototype includes 8 pre-seeded Indian locations representing diverse climate vulnerabilities:

| City | State | PIN Code | Primary Vulnerability | Sample Score |
|---|---|---|---|---|
| **Kanpur** | Uttar Pradesh | 208001 | High Heat & Groundwater Depletion | 72 / 100 (High) |
| **Mumbai** | Maharashtra | 400001 | Intense Coastal Monsoon & Heavy Flood Risk | 68 / 100 (High) |
| **Jaipur** | Rajasthan | 302001 | Severe Water Stress & Summer Heat Waves | 58 / 100 (High) |
| **Chennai** | Tamil Nadu | 600001 | Coastal Flood Exposure & Low Elevation | 72 / 100 (High) |
| **New Delhi** | Delhi | 110001 | Extreme Summer Heat & Water Table Drop | 64 / 100 (High) |
| **Kolkata** | West Bengal | 700001 | Riverine Proximity & Flat Topography | 62 / 100 (High) |
| **Lucknow** | Uttar Pradesh | 226001 | River Basin Flood Vulnerability | 61 / 100 (High) |
| **Bengaluru** | Karnataka | 560001 | High Elevation Buffer, Moderate Water Stress | 44 / 100 (Moderate) |

---

## 8. REST API Documentation

### `GET /health`
Returns system status, active providers, and current engine mode.
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "mode": "demo",
  "engine": "weighted",
  "demo_mode": true,
  "providers": {
    "IMD": "demo",
    "CGWB": "demo",
    "OSM": "available",
    "Elevation": "demo",
    "Satellite": "demo"
  }
}
```

### `GET /locations/search?q={query}&type={pincode|address|auto}`
Search locations by PIN code or address string. Returns structured matches with coordinates.

### `GET /locations/demo`
Lists all 8 pre-seeded Indian benchmark locations.

### `POST /climate/analyze`
Analyze environmental and terrain features for any latitude/longitude.
**Request:**
```json
{
  "latitude": 26.4499,
  "longitude": 80.3319,
  "location_name": "Kanpur",
  "pin_code": "208001"
}
```
**Response:**
```json
{
  "overall_score": 72,
  "risk_level": "High",
  "flood_risk": 68,
  "water_stress": 74,
  "heat_risk": 81,
  "terrain_risk": 42,
  "confidence": {
    "data_completeness": 90,
    "freshness": 75,
    "spatial_coverage": 80,
    "overall": 82
  },
  "engine": "weighted-mvp"
}
```

### `POST /compare`
Compare two locations side-by-side with dimensional delta calculations.

---

## 9. Data Sources & Attribution

- **IMD (India Meteorological Department)**: Historical precipitation and temperature records.
- **CGWB (Central Ground Water Board)**: Aquifer status and groundwater table depth.
- **OpenStreetMap & CARTO**: Base map tiles and open geospatial geographic features.
- **Public Elevation Data**: Topographic elevation and slope profiles.

---

## 10. Legal & Ethical Disclaimer

> **Notice**: ClimaScore is an environmental risk indicator and decision-support tool designed for informational and planning purposes. It is **not** a financial guarantee, insurance policy, engineering certification, or legal title verification. All property buyers and developers must conduct independent on-site hydrological and geotechnical surveys prior to executing property agreements.
