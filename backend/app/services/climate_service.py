"""
ClimaScore — Climate Analysis Service
Orchestrates data providers, risk engine, and ML predictions to produce analysis.
Supports both physical baseline mode and hybrid physics-ML fused risk assessment.
"""
import uuid
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from ..models.schemas import (
    ClimateAnalysisResponse, LocationResult, RiskLevel, DataStatus,
    EngineMode, TrendData, ConfidenceBreakdown, DataSourceInfo,
    MLPredictionResult, MLModelPrediction
)
from ..data.seed_data import DEMO_CLIMATE_DATA, DEMO_LOCATIONS, DEMO_DATA_SOURCES
from .risk_engine import (
    calculate_overall_score, compute_flood_risk, compute_water_stress,
    compute_heat_risk, compute_terrain_risk, get_risk_level, get_risk_level_hi,
    generate_contributors, generate_recommendations, calculate_confidence
)
from .hybrid_risk_engine import get_hybrid_risk_engine

logger = logging.getLogger(__name__)

DISCLAIMER = (
    "ClimaScore is an environmental risk indicator and decision-support tool. "
    "It is not a guarantee of property safety, future climate conditions, "
    "legal suitability, or investment performance. Always consult local authorities "
    "and professionals before making property decisions."
)

DISCLAIMER_HI = (
    "ClimaScore एक पर्यावरणीय जोखिम संकेतक और निर्णय-सहायता उपकरण है। "
    "यह संपत्ति सुरक्षा, भविष्य की जलवायु स्थितियों, कानूनी उपयुक्तता, "
    "या निवेश प्रदर्शन की गारंटी नहीं है। संपत्ति निर्णय लेने से पहले "
    "हमेशा स्थानीय अधिकारियों और पेशेवरों से परामर्श करें।"
)


class ClimateAnalysisService:
    """Main analysis orchestrator — supports demo mode AND real data mode."""

    def __init__(self, demo_mode: bool = True, ml_mode: str = "weighted"):
        self.demo_mode = demo_mode
        self.ml_mode = ml_mode
        self._cache: Dict[str, ClimateAnalysisResponse] = {}
        self._ml_engine = None
        self._hybrid_engine = None
        self._real_data_service = None
        self._init_engines()
        self._init_real_data()

    def _init_engines(self):
        """Initialize ML and Hybrid engines gracefully."""
        try:
            from ..ml.ml_engine import get_ml_engine
            self._ml_engine = get_ml_engine()
            self._hybrid_engine = get_hybrid_risk_engine()
            if self._ml_engine and self._ml_engine.is_loaded:
                logger.info("🧠 ML Engine loaded with trained models & Hybrid Engine ready")
        except Exception as e:
            logger.warning(f"⚠️ Engine initialization note: {e}")

    def _init_real_data(self):
        """Initialize real data service for live API-driven analysis."""
        try:
            from .real_data_service import get_real_data_service
            self._real_data_service = get_real_data_service()
            logger.info("🌍 Real Data Service initialized — API-driven climate analysis ready")
        except Exception as e:
            logger.warning(f"⚠️ Real Data Service init note: {e}")

    def _get_ml_predictions(self, features: Dict[str, Any]) -> Optional[MLPredictionResult]:
        """Run ML predictions across all trained algorithms."""
        if self._ml_engine is None or not self._ml_engine.is_loaded:
            return None 
        try:
            raw_result = self._ml_engine.predict(features)
            models = {}
            for key, val in raw_result.get("models", {}).items():
                models[key] = MLModelPrediction(**val)
            return MLPredictionResult(
                ml_available=raw_result.get("ml_available", False),
                ensemble_score=raw_result.get("ensemble_score"),
                ensemble_risk_category=raw_result.get("ensemble_risk_category"),
                models=models,
            )
        except Exception as e:
            logger.warning(f"ML prediction error: {e}")
            return None

    def get_ml_status(self) -> Dict:
        """Get ML engine and registry status."""
        if self._ml_engine is None:
            return {"ml_engine_loaded": False, "models": {}, "training_info": None}
        return self._ml_engine.get_status()

    async def analyze(
        self,
        latitude: float,
        longitude: float,
        location_name: Optional[str] = None,
        pin_code: Optional[str] = None
    ) -> ClimateAnalysisResponse:
        """Run climate risk analysis for a location.
        For non-demo locations, uses REAL data APIs when available."""
        # Check cache
        cache_key = f"{round(latitude, 4)}:{round(longitude, 4)}:{self.ml_mode}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Check if this is a known demo location
        is_demo_location = False
        for loc in DEMO_LOCATIONS:
            if (abs(loc["latitude"] - latitude) < 0.05 and
                abs(loc["longitude"] - longitude) < 0.05):
                is_demo_location = True
                break

        # For non-demo locations, try REAL data service first
        if not is_demo_location and self._real_data_service is not None:
            try:
                result = await self._real_data_service.analyze(
                    latitude, longitude, location_name, pin_code,
                    ml_mode=self.ml_mode
                )
                self._cache[cache_key] = result
                return result
            except Exception as e:
                logger.warning(f"Real data service failed, falling back to demo: {e}")

        # Get features (demo fallback)
        features, data_status, location = self._get_features(
            latitude, longitude, location_name, pin_code
        )

        # 1. Compute physical baseline risks
        if data_status == "demo" and features.get("flood_risk") is not None:
            phys_flood = features["flood_risk"]
            phys_water = features["water_stress"]
            phys_heat = features["heat_risk"]
            phys_terrain = features["terrain_risk"]
        else:
            phys_flood = compute_flood_risk(features)
            phys_water = compute_water_stress(features)
            phys_heat = compute_heat_risk(features)
            phys_terrain = compute_terrain_risk(features)

        phys_overall = calculate_overall_score(phys_flood, phys_water, phys_heat, phys_terrain)

        # 2. Extract ML features
        ml_features = {
            k: v for k, v in features.items()
            if k not in ("trends", "flood_risk", "water_stress", "heat_risk", "terrain_risk")
        }

        # 3. Compute hybrid assessment
        hybrid_result = None
        if self._hybrid_engine is not None:
            try:
                hybrid_result = self._hybrid_engine.compute_hybrid_assessment(ml_features)
            except Exception as e:
                logger.warning(f"Hybrid engine error: {e}")

        # Determine active scores based on mode
        if self.ml_mode in ("hybrid", "ml-ensemble") and hybrid_result:
            flood_risk = hybrid_result["flood_risk"]
            water_stress = hybrid_result["water_stress"]
            heat_risk = hybrid_result["heat_risk"]
            terrain_risk = hybrid_result["terrain_risk"]
            overall = hybrid_result["overall_score"]
        else:
            flood_risk = phys_flood
            water_stress = phys_water
            heat_risk = phys_heat
            terrain_risk = phys_terrain
            overall = phys_overall

        risk_level = get_risk_level(overall)

        # Confidence
        confidence_data = calculate_confidence(data_status, features)

        # Contributors
        contributors = generate_contributors(
            flood_risk, water_stress, heat_risk, terrain_risk, features
        )

        # Recommendations
        recommendations = generate_recommendations(
            flood_risk, water_stress, heat_risk, terrain_risk
        )

        # Trends
        trend_data = features.get("trends", {
            "years": [2019, 2020, 2021, 2022, 2023, 2024],
            "rainfall": [800, 820, 810, 830, 815, 805],
            "temperature": [25.0, 25.1, 25.2, 25.3, 25.4, 25.3],
            "groundwater": [12.0, 12.5, 13.0, 13.5, 14.0, 14.5],
            "risk_score": [50, 52, 53, 55, 56, 55]
        })

        # Data sources
        sources = [
            DataSourceInfo(
                **s,
                retrieved_at=datetime.now().isoformat()
            )
            for s in DEMO_DATA_SOURCES
        ]

        # ML Predictions across all models
        ml_predictions = self._get_ml_predictions(ml_features)

        # Attach hybrid audit details to raw_features for transparent governance
        raw_feats_payload = {
            k: v for k, v in features.items()
            if k not in ("trends", "flood_risk", "water_stress", "heat_risk", "terrain_risk")
        }
        if hybrid_result:
            raw_feats_payload["hybrid_assessment"] = hybrid_result

        analysis_id = str(uuid.uuid4())[:12]
        engine = EngineMode.WEIGHTED if self.ml_mode == "weighted" else EngineMode.ML_ENSEMBLE

        response = ClimateAnalysisResponse(
            id=analysis_id,
            location=location,
            overall_score=overall,
            risk_level=risk_level,
            risk_level_hi=get_risk_level_hi(risk_level),
            flood_risk=flood_risk,
            water_stress=water_stress,
            heat_risk=heat_risk,
            terrain_risk=terrain_risk,
            confidence=ConfidenceBreakdown(**confidence_data),
            engine=engine,
            data_status=DataStatus(data_status),
            contributors=contributors,
            trends=TrendData(**trend_data),
            recommendations=recommendations,
            data_sources=sources,
            raw_features=raw_feats_payload,
            ml_predictions=ml_predictions,
            analyzed_at=datetime.now().isoformat(),
            disclaimer=DISCLAIMER,
            disclaimer_hi=DISCLAIMER_HI
        )

        self._cache[cache_key] = response
        return response

    def compare_scoring_pipelines(self, lat: float, lon: float, location_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Compare old physical scoring pipeline with new hybrid ML scoring pipeline
        for empirical validation without altering live production outputs.
        """
        features, data_status, location = self._get_features(lat, lon, location_name, None)
        ml_features = {
            k: v for k, v in features.items()
            if k not in ("trends", "flood_risk", "water_stress", "heat_risk", "terrain_risk")
        }

        # Old physical score
        phys_flood = compute_flood_risk(features)
        phys_water = compute_water_stress(features)
        phys_heat = compute_heat_risk(features)
        phys_terrain = compute_terrain_risk(features)
        phys_overall = calculate_overall_score(phys_flood, phys_water, phys_heat, phys_terrain)

        # New hybrid score
        hybrid_res = get_hybrid_risk_engine().compute_hybrid_assessment(ml_features)

        return {
            "location": location.name,
            "coordinates": {"latitude": lat, "longitude": lon},
            "old_scoring_pipeline": {
                "overall_score": phys_overall,
                "flood_risk": phys_flood,
                "water_stress": phys_water,
                "heat_risk": phys_heat,
                "terrain_risk": phys_terrain,
                "risk_level": get_risk_level(phys_overall).value
            },
            "new_hybrid_pipeline": {
                "overall_score": hybrid_res["overall_score"],
                "flood_risk": hybrid_res["flood_risk"],
                "water_stress": hybrid_res["water_stress"],
                "heat_risk": hybrid_res["heat_risk"],
                "terrain_risk": hybrid_res["terrain_risk"],
                "risk_level": get_risk_level(hybrid_res["overall_score"]).value,
            },
            "deltas": hybrid_res.get("score_deltas", {}),
            "scientific_justifications": hybrid_res.get("scientific_justifications", []),
            "ml_ensemble_predictions": hybrid_res.get("ml_dimension_predictions", {})
        }

    def forecast_location_lstm(self, lat: float, lon: float) -> Dict[str, Any]:
        """Generate LSTM time-series forecasts for location historical observations."""
        features, _, location = self._get_features(lat, lon, None, None)
        trends = features.get("trends", {})
        if self._ml_engine is not None:
            forecast = self._ml_engine.forecast_climate_trends(trends)
            forecast["location"] = location.name
            return forecast
        return {"forecast_available": False, "error": "ML engine not available"}

    def _get_features(self, lat: float, lon: float,
                      name: Optional[str], pin_code: Optional[str]):
        """Get climate features — demo data or computed."""
        for loc in DEMO_LOCATIONS:
            if (abs(loc["latitude"] - lat) < 0.05 and
                abs(loc["longitude"] - lon) < 0.05):
                location = LocationResult(
                    id=loc["id"],
                    name=loc["name"],
                    name_hi=loc.get("name_hi"),
                    pin_code=loc.get("pin_code"),
                    latitude=lat,
                    longitude=lon,
                    state=loc.get("state"),
                    state_hi=loc.get("state_hi"),
                    district=loc.get("district"),
                    district_hi=loc.get("district_hi"),
                    source=DataStatus.DEMO
                )
                features = DEMO_CLIMATE_DATA.get(loc["id"], {})
                return features, "demo", location

        location = LocationResult(
            id=f"loc-{str(uuid.uuid4())[:8]}",
            name=name or f"{round(lat, 4)}, {round(lon, 4)}",
            pin_code=pin_code,
            latitude=lat,
            longitude=lon,
            source=DataStatus.DEMO
        )

        nearest = self._find_nearest_demo(lat, lon)
        if nearest:
            base = DEMO_CLIMATE_DATA.get(nearest["id"], {})
            dist = ((nearest["latitude"] - lat) ** 2 + (nearest["longitude"] - lon) ** 2) ** 0.5
            import random
            random.seed(int(lat * 1000) + int(lon * 1000))

            features = {
                "annual_rainfall_mm": base.get("annual_rainfall_mm", 800) + random.randint(-100, 100),
                "avg_temperature_c": base.get("avg_temperature_c", 25) + random.uniform(-1, 1),
                "groundwater_level_m": base.get("groundwater_level_m", 15) + random.uniform(-3, 3),
                "groundwater_decline_pct": max(0, base.get("groundwater_decline_pct", 10) + random.uniform(-5, 5)),
                "elevation_m": max(1, base.get("elevation_m", 100) + random.randint(-50, 50)),
                "slope_deg": max(0, base.get("slope_deg", 2) + random.uniform(-1, 1)),
                "distance_to_water_km": max(0.1, base.get("distance_to_water_km", 5) + random.uniform(-2, 2)),
                "ndvi": max(0.05, min(0.8, base.get("ndvi", 0.25) + random.uniform(-0.1, 0.1))),
                "urban_density": max(0.1, min(1.0, base.get("urban_density", 0.6) + random.uniform(-0.15, 0.15))),
                "flood_events_5yr": max(0, base.get("flood_events_5yr", 3) + random.randint(-2, 2)),
                "heavy_rain_days_yr": max(0, base.get("heavy_rain_days_yr", 15) + random.randint(-5, 5)),
                "extreme_heat_days_yr": max(0, base.get("extreme_heat_days_yr", 30) + random.randint(-10, 10)),
                "lst_c": base.get("lst_c", 36) + random.uniform(-2, 2),
                "trends": base.get("trends", {
                    "years": [2019, 2020, 2021, 2022, 2023, 2024],
                    "rainfall": [800, 820, 810, 830, 815, 805],
                    "temperature": [25.0, 25.1, 25.2, 25.3, 25.4, 25.3],
                    "groundwater": [12.0, 12.5, 13.0, 13.5, 14.0, 14.5],
                    "risk_score": [50, 52, 53, 55, 56, 55]
                })
            }
            return features, "demo", location

        return {}, "unavailable", location

    def _find_nearest_demo(self, lat: float, lon: float):
        nearest = None
        min_dist = float("inf")
        for loc in DEMO_LOCATIONS:
            dist = ((loc["latitude"] - lat) ** 2 + (loc["longitude"] - lon) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                nearest = loc
        return nearest
