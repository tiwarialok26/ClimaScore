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
            "Satellite": "demo"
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
    return {
        "mode": "demo" if DEMO_MODE else "live",
        "seed_locations": 8,
        "data_status": "Demo dataset for hackathon prototype.",
        "ml_model": "Not trained — using weighted MVP engine" if ML_MODE == "weighted" else "XGBoost model loaded"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
