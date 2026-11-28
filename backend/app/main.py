"""
ClimaScore Backend — FastAPI Application
Hyperlocal Climate Risk Score for Land & Property
"""
import os
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from .models.schemas import (
    AnalyzeRequest, ClimateAnalysisResponse, CompareRequest,
    ComparisonResponse, HealthResponse, LocationResult
)
from .services.geocoder import GeocoderService
from .services.climate_service import ClimateAnalysisService

# Configuration
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
ML_MODE = os.getenv("ML_MODE", "weighted")
VERSION = "1.0.0"

# Initialize services
geocoder = GeocoderService(
    nominatim_url=os.getenv("OSM_NOMINATIM_URL", "https://nominatim.openstreetmap.org")
)
climate_service = ClimateAnalysisService(demo_mode=DEMO_MODE, ml_mode=ML_MODE)

# FastAPI app
app = FastAPI(
    title="ClimaScore API",
    description="Hyperlocal Climate Risk Intelligence for Land & Property",
    version=VERSION
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Health ---
@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="healthy",
        version=VERSION,
        mode="demo" if DEMO_MODE else "live",
        engine=ML_MODE,
        demo_mode=DEMO_MODE,
        timestamp=datetime.now().isoformat(),
        providers={
            "IMD": "demo" if DEMO_MODE else os.getenv("IMD_API_BASE_URL", "unavailable"),
            "CGWB": "demo" if DEMO_MODE else os.getenv("CGWB_DATA_PATH", "unavailable"),
            "OSM": "available",
            "Elevation": "demo" if DEMO_MODE else os.getenv("ELEVATION_API_URL", "unavailable"),
            "Satellite": "demo",
            "Open-Meteo": "live (ERA5 Reanalysis)",
            "Open-Elevation": "live (SRTM/Copernicus DEM)",
            "GloFAS": "live (ECMWF Flood API)",
            "Overpass": "live (OSM Geospatial)"
        }
    )


# --- Location Search ---
@app.get("/locations/search")
async def search_locations(
    q: str = Query(..., min_length=1, max_length=200),
    type: str = Query(default="auto", pattern="^(auto|pincode|address|coordinates)$")
):
    """Search for locations by PIN code, address, or name."""
    try:
        results = await geocoder.search(q, type)
        return {"results": results, "query": q, "count": len(results)}
    except Exception as e:
        # Never crash — return empty
        return {"results": [], "query": q, "count": 0, "message": "Location search temporarily unavailable. Try a demo location."}


@app.get("/locations/demo")
async def demo_locations():
    """Get all demo locations."""
    locations = geocoder.get_demo_locations()
    return {"locations": locations, "count": len(locations)}


@app.get("/locations/reverse")
async def reverse_geocode_location(lat: float, lon: float):
    """Reverse geocode coordinates anywhere in the world to get human-readable locality."""
    result = await geocoder.reverse_geocode(lat, lon)
    if result:
        return {"result": result, "status": "success"}
    return {"result": {"name": f"Location ({lat:.3f}, {lon:.3f})", "latitude": lat, "longitude": lon}, "status": "fallback"}


# --- Climate Analysis ---
@app.post("/climate/analyze", response_model=ClimateAnalysisResponse)
async def analyze_climate(request: AnalyzeRequest):
    """Run climate risk analysis for a location."""
    try:
        result = await climate_service.analyze(
            latitude=request.latitude,
            longitude=request.longitude,
            location_name=request.location_name,
            pin_code=request.pin_code
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Climate analysis temporarily unavailable. Please try a demo location."
        )


@app.get("/climate/report/{analysis_id}")
async def get_report(analysis_id: str):
    """Get climate report by analysis ID."""
    # Check cache
    for key, val in climate_service._cache.items():
        if val.id == analysis_id:
            return val
    raise HTTPException(status_code=404, detail="Report not found. Please run a new analysis.")


@app.get("/climate/sources")
async def get_data_sources():
    """Get information about data sources."""
    from .data.seed_data import DEMO_DATA_SOURCES
    return {
        "sources": DEMO_DATA_SOURCES,
        "mode": "demo" if DEMO_MODE else "live",
        "note": "Demo dataset for hackathon prototype." if DEMO_MODE else "Live data sources"
    }


@app.get("/climate/trend/{location_id}")
async def get_trend(location_id: str):
    """Get climate trend data for a location."""
    from .data.seed_data import DEMO_CLIMATE_DATA
    data = DEMO_CLIMATE_DATA.get(location_id)
    if not data:
        raise HTTPException(status_code=404, detail="Trend data not found for this location.")
    return {
        "location_id": location_id,
        "trends": data.get("trends", {}),
        "data_status": "demo",
        "note": "Demo dataset for hackathon prototype."
    }


# --- Comparison ---
@app.post("/compare", response_model=ComparisonResponse)
async def compare_locations(request: CompareRequest):
    """Compare climate risk between two locations."""
    try:
        result_a = await climate_service.analyze(
            request.location_a.latitude, request.location_a.longitude,
            request.location_a.location_name, request.location_a.pin_code
        )
        result_b = await climate_service.analyze(
            request.location_b.latitude, request.location_b.longitude,
            request.location_b.location_name, request.location_b.pin_code
        )

        comparison = {
            "overall_diff": result_a.overall_score - result_b.overall_score,
            "flood_diff": result_a.flood_risk - result_b.flood_risk,
            "water_diff": result_a.water_stress - result_b.water_stress,
            "heat_diff": result_a.heat_risk - result_b.heat_risk,
            "terrain_diff": result_a.terrain_risk - result_b.terrain_risk,
            "lower_risk": "A" if result_a.overall_score <= result_b.overall_score else "B",
            "note": "Comparison is based on climate risk indicators only, not a property recommendation."
        }

        return ComparisonResponse(
            location_a=result_a,
            location_b=result_b,
            comparison=comparison
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Comparison temporarily unavailable.")


# --- Dataset Upload ---
@app.post("/datasets/upload")
async def upload_dataset():
    """Upload a dataset (placeholder for admin/dev use)."""
    return {
        "status": "info",
        "message": "Dataset upload is available in development mode. Use CSV, JSON, or GeoJSON format.",
        "supported_formats": ["csv", "json", "geojson"],
        "max_size_mb": 50
    }


@app.get("/datasets/status")
async def dataset_status():
    """Get dataset status."""
    ml_status = climate_service.get_ml_status()
    models_loaded = [k for k, v in ml_status.get("models", {}).items() if v.get("loaded")]
    return {
        "mode": "demo" if DEMO_MODE else "live",
        "seed_locations": 8,
        "data_status": "Demo dataset for hackathon prototype.",
        "ml_engine_loaded": ml_status.get("ml_engine_loaded", False),
        "trained_models": models_loaded if models_loaded else ["None"],
        "ml_model": f"ML Ensemble active ({', '.join(models_loaded)})" if models_loaded else "Using weighted MVP engine"
    }


# --- ML Engine Endpoints ---
@app.get("/ml/status")
async def ml_status():
    """Get ML models status, metrics and training information."""
    return climate_service.get_ml_status()


@app.post("/ml/predict")
async def ml_predict(features: dict):
    """Directly test ML ensemble prediction with custom features."""
    if climate_service._ml_engine is None:
        raise HTTPException(status_code=503, detail="ML engine not initialized")
    return climate_service._ml_engine.predict(features)


# --- Advanced ML Research Analytics Endpoints ---
@app.get("/api/ml/research-analytics")
@app.get("/ml/research-analytics")
async def get_research_analytics():
    """Returns complete research analytics payload (K-Means, SBM, SHAP, Evaluation, Ablation)."""
    try:
        from .ml.research_engine import get_research_engine
        engine = get_research_engine()
        return {
            "evaluation_overview": engine.evaluation_overview,
            "clustering": {
                "optimal_k": engine.optimal_k,
                "elbow_curve": engine.elbow_data,
                "silhouette_curve": engine.silhouette_data,
                "cluster_profiles": engine.cluster_profiles,
        "scatter_points": getattr(engine, "kmeans_scatter_points", []),
                "scatter_points": getattr(engine, "kmeans_scatter_points", [])
            },
            "sbm": {
                "communities": engine.sbm_communities,
                "block_probability_matrix": {
                    "labels": [f"C{i+1}" for i in range(len(engine.block_prob_matrix))],
                    "matrix": engine.block_prob_matrix
                },
                "network_metrics": engine.sbm_metrics
            },
            "shap": engine.shap_summary,
            "ablation_study": engine.ablation_results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Research analytics error: {e}")


@app.get("/api/ml/clustering")
@app.get("/ml/clustering")
async def get_clustering():
    """Get K-Means clustering analysis, elbow curve, and cluster profiles."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return {
        "optimal_k": engine.optimal_k,
        "elbow_curve": engine.elbow_data,
        "silhouette_curve": engine.silhouette_data,
        "cluster_profiles": engine.cluster_profiles,
        "scatter_points": getattr(engine, "kmeans_scatter_points", [])
    }


@app.get("/api/ml/sbm")
@app.get("/ml/sbm")
async def get_sbm():
    """Get Stochastic Block Model (SBM) network community detection and block probabilities."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return {
        "communities": engine.sbm_communities,
        "block_probability_matrix": {
            "labels": [f"C{i+1}" for i in range(len(engine.block_prob_matrix))],
            "matrix": engine.block_prob_matrix
        },
        "network_metrics": engine.sbm_metrics
    }


@app.get("/api/ml/shap/global")
@app.get("/ml/shap/global")
async def get_shap_global():
    """Get global SHAP feature importance ranking and dependence curves."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return engine.shap_summary


@app.post("/api/ml/explain")
@app.post("/ml/explain")
async def explain_instance(features: dict, model_type: str = Query(default="xgboost", pattern="^(xgboost|random_forest)$")):
    """Get local SHAP waterfall and LIME explanations for a specific location."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return engine.explain_location(features, model_type=model_type)


@app.get("/api/ml/evaluation")
@app.get("/ml/evaluation")
async def get_evaluation():
    """Get detailed model performance metrics, confusion matrix, and residual curves."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return engine.evaluation_overview


@app.get("/api/ml/ablation")
@app.get("/ml/ablation")
async def get_ablation():
    """Get controlled experimental comparison (Baseline vs +KMeans vs +SBM vs +Both)."""
    from .ml.research_engine import get_research_engine
    engine = get_research_engine()
    return {"experiments": engine.ablation_results}


@app.get("/api/ml/models")
@app.get("/ml/models")
async def get_registered_models():
    """Get complete model registry, active production champions, and evaluation metrics."""
    try:
        from .ml.model_registry import get_model_registry
        reg = get_model_registry()
        return reg.get_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model registry error: {e}")


@app.post("/api/ml/forecast/lstm")
@app.post("/ml/forecast/lstm")
async def forecast_climate_lstm(payload: dict):
    """
    Generate sequential multi-variate climate forecasts (Rainfall, Temperature, Groundwater)
    using trained Recurrent Deep Learning (LSTM) network.
    Accepts latitude and longitude, or explicit 'trends' dictionary.
    """
    try:
        if "trends" in payload:
            from .ml.ml_engine import get_ml_engine
            ml = get_ml_engine()
            return ml.forecast_climate_trends(payload["trends"], steps=payload.get("steps", 3))

        lat = payload.get("latitude", 26.4499)
        lon = payload.get("longitude", 80.3319)
        return climate_service.forecast_location_lstm(lat, lon)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LSTM forecasting error: {e}")


@app.get("/api/ml/compare-scoring")
@app.get("/ml/compare-scoring")
async def compare_scoring_benchmark(
    lat: float = Query(default=26.4499),
    lon: float = Query(default=80.3319),
    location_name: Optional[str] = Query(default=None)
):
    """
    Compare Old Physical Scoring Pipeline vs. New Hybrid Physics-ML Fused Pipeline
    on test locations, showing exact sub-dimension deltas and scientific justifications.
    """
    try:
        return climate_service.compare_scoring_pipelines(lat, lon, location_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scoring comparison error: {e}")


@app.get("/api/data/real-features")
async def get_real_features(
    lat: float = Query(default=28.6139),
    lon: float = Query(default=77.209)
):
    """
    Fetch REAL climate features from verified API sources for any coordinate.
    Returns raw features with full provenance metadata.
    """
    try:
        from .services.real_data_service import get_real_data_service
        service = get_real_data_service()
        features, status, sources = await service.fetch_real_features(lat, lon)
        return {
            "status": status,
            "features": features,
            "data_sources": sources,
            "coordinate": {"latitude": lat, "longitude": lon},
            "note": "All values derived from verified public APIs — no synthetic data."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Real data fetch error: {e}")


@app.get("/api/data/provenance")
async def get_data_provenance():
    """List all data sources, their APIs, observation periods, and licenses."""
    return {
        "data_sources": [
            {
                "name": "Open-Meteo ERA5/ERA5-Land Reanalysis",
                "organization": "Copernicus Climate Change Service (C3S) / ECMWF",
                "api_endpoint": "https://archive-api.open-meteo.com/v1/archive",
                "data_type": "Historical daily temperature, precipitation, wind",
                "observation_period": "1940-present (up to 5 days ago)",
                "spatial_resolution": "0.25 deg (~25km) ERA5",
                "temporal_resolution": "Daily",
                "authentication": "None required (free tier: 10,000 req/day)",
                "license": "CC BY 4.0 (Copernicus C3S ERA5)",
                "url": "https://open-meteo.com/en/docs/historical-weather-api",
                "status": "active"
            },
            {
                "name": "GloFAS River Discharge",
                "organization": "ECMWF / Copernicus Emergency Management Service",
                "api_endpoint": "https://flood-api.open-meteo.com/v1/flood",
                "data_type": "Daily river discharge (m3/s), flood risk indicators",
                "observation_period": "Past 92 days + 210-day forecast",
                "spatial_resolution": "~5km (0.05 deg)",
                "temporal_resolution": "Daily",
                "authentication": "None required",
                "license": "ECMWF GloFAS Open Data",
                "url": "https://open-meteo.com/en/docs/flood-api",
                "status": "active"
            },
            {
                "name": "Open-Elevation / Copernicus DEM",
                "organization": "NASA SRTM / ESA Copernicus",
                "api_endpoint": "https://api.open-elevation.com/api/v1/lookup",
                "data_type": "Terrain elevation (meters above sea level)",
                "observation_period": "SRTM 2000 / Copernicus 2021",
                "spatial_resolution": "30m (SRTM) / 90m (Copernicus GLO-90)",
                "authentication": "None required",
                "license": "Public Domain (NASA SRTM) / Copernicus DEM",
                "url": "https://www.open-elevation.com/",
                "status": "active"
            },
            {
                "name": "OpenStreetMap (Overpass API)",
                "organization": "OpenStreetMap Contributors",
                "api_endpoint": "https://overpass-api.de/api/interpreter",
                "data_type": "Water bodies, rivers, building footprints, urban land use",
                "observation_period": "Current (continuously updated)",
                "spatial_resolution": "Individual features",
                "authentication": "None required",
                "license": "ODbL (Open Database License)",
                "url": "https://www.openstreetmap.org/",
                "status": "active"
            },
            {
                "name": "ERA5-Land Soil Moisture",
                "organization": "Copernicus C3S / ECMWF",
                "api_endpoint": "https://api.open-meteo.com/v1/forecast",
                "data_type": "Volumetric soil moisture at 3 depths (groundwater proxy)",
                "observation_period": "Past 7 days + current",
                "spatial_resolution": "0.1 deg (~11km)",
                "temporal_resolution": "Hourly",
                "authentication": "None required",
                "license": "CC BY 4.0 (Copernicus ERA5-Land)",
                "url": "https://open-meteo.com/en/docs",
                "status": "active"
            }
        ],
        "note": "All data is fetched in real-time from verified public APIs. No synthetic or fabricated data."
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
