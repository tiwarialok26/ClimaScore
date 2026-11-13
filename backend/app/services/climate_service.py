"""
ClimaScore — Climate Analysis Service
Orchestrates data providers and risk engine to produce analysis.
"""
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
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
    """Main analysis orchestrator."""

    def __init__(self, demo_mode: bool = True, ml_mode: str = "weighted"):
        self.demo_mode = demo_mode
        self.ml_mode = ml_mode
        self._cache: Dict[str, ClimateAnalysisResponse] = {}
        self._ml_engine = None
        self._init_ml_engine()

    def _init_ml_engine(self):
        """Initialize ML engine (graceful — never crashes if models aren't available)."""
        try:
            from ..ml.ml_engine import get_ml_engine
            self._ml_engine = get_ml_engine()
            if self._ml_engine.is_loaded:
                import logging
                logging.getLogger(__name__).info("🧠 ML Engine loaded with trained models")
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"⚠️ ML Engine not available: {e}")
            self._ml_engine = None

    def _get_ml_predictions(self, features: Dict[str, Any]) -> Optional[MLPredictionResult]:
        """Run ML predictions if engine is available. Never crashes."""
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
            import logging
            logging.getLogger(__name__).warning(f"ML prediction error: {e}")
            return None

    def get_ml_status(self) -> Dict:
        """Get ML engine status for the API."""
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
        """Run full climate risk analysis for a location."""
        # Check cache
        cache_key = f"{round(latitude, 4)}:{round(longitude, 4)}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Get features (demo or live)
        features, data_status, location = self._get_features(
            latitude, longitude, location_name, pin_code
        )

        # Compute individual risks
        if data_status == "demo" and features.get("flood_risk") is not None:
            # Use pre-computed demo values
            flood_risk = features["flood_risk"]
            water_stress = features["water_stress"]
            heat_risk = features["heat_risk"]
            terrain_risk = features["terrain_risk"]
        else:
            # Compute from features
            flood_risk = compute_flood_risk(features)
            water_stress = compute_water_stress(features)
            heat_risk = compute_heat_risk(features)
            terrain_risk = compute_terrain_risk(features)

        # Overall score
        overall = calculate_overall_score(flood_risk, water_stress, heat_risk, terrain_risk)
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

        # Build response
        analysis_id = str(uuid.uuid4())[:12]
        engine = EngineMode.WEIGHTED if self.ml_mode == "weighted" else EngineMode.ML_ENSEMBLE

        # Run ML predictions (additive — does not affect weighted scores)
        ml_features = {
            k: v for k, v in features.items()
            if k not in ("trends", "flood_risk", "water_stress", "heat_risk", "terrain_risk")
        }
        ml_predictions = self._get_ml_predictions(ml_features)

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
            raw_features={
                k: v for k, v in features.items()
                if k not in ("trends", "flood_risk", "water_stress", "heat_risk", "terrain_risk")
            },
            ml_predictions=ml_predictions,
            analyzed_at=datetime.now().isoformat(),
            disclaimer=DISCLAIMER,
            disclaimer_hi=DISCLAIMER_HI
        )

        self._cache[cache_key] = response
        return response

    def _get_features(self, lat: float, lon: float,
                      name: Optional[str], pin_code: Optional[str]):
        """Get climate features — demo data or computed."""
        # Check demo locations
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

        # For non-demo locations, generate estimated features
        location = LocationResult(
            id=f"loc-{str(uuid.uuid4())[:8]}",
            name=name or f"{round(lat, 4)}, {round(lon, 4)}",
            pin_code=pin_code,
            latitude=lat,
            longitude=lon,
            source=DataStatus.DEMO
        )

        # Find nearest demo location and interpolate
        nearest = self._find_nearest_demo(lat, lon)
        if nearest:
            base = DEMO_CLIMATE_DATA.get(nearest["id"], {})
            # Slightly vary the features based on distance
            dist = ((nearest["latitude"] - lat) ** 2 + (nearest["longitude"] - lon) ** 2) ** 0.5
            variation = min(dist * 2, 15)
            import random
            random.seed(int(lat * 1000) + int(lon * 1000))  # Deterministic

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
                    "rainfall": [800, 810, 790, 820, 800, 805],
                    "temperature": [25.0, 25.1, 25.2, 25.3, 25.2, 25.3],
                    "groundwater": [12.0, 12.5, 13.0, 13.5, 14.0, 14.5],
                    "risk_score": [50, 51, 52, 53, 54, 53]
                })
            }
            return features, "demo", location

        # Absolute fallback
        features = {
            "annual_rainfall_mm": 800,
            "avg_temperature_c": 25.0,
            "groundwater_level_m": 15.0,
            "groundwater_decline_pct": 8.0,
            "elevation_m": 100,
            "slope_deg": 2.0,
            "distance_to_water_km": 5.0,
            "ndvi": 0.25,
            "urban_density": 0.5,
            "flood_events_5yr": 2,
            "heavy_rain_days_yr": 12,
            "extreme_heat_days_yr": 25,
            "lst_c": 35.0,
            "trends": {
                "years": [2019, 2020, 2021, 2022, 2023, 2024],
                "rainfall": [800, 810, 790, 820, 800, 805],
                "temperature": [25.0, 25.1, 25.2, 25.3, 25.2, 25.3],
                "groundwater": [12.0, 12.5, 13.0, 13.5, 14.0, 14.5],
                "risk_score": [45, 46, 47, 48, 49, 48]
            }
        }
        return features, "demo", location

    def _find_nearest_demo(self, lat: float, lon: float):
        """Find nearest demo location."""
        min_dist = float('inf')
        nearest = None
        for loc in DEMO_LOCATIONS:
            dist = ((loc["latitude"] - lat) ** 2 + (loc["longitude"] - lon) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                nearest = loc
        return nearest
