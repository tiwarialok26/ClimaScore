"""
ClimaScore — Geospatial Buffer Analysis
Categorizes water proximity buffer zones and computes spatial density indicators.
"""
import math
from typing import Dict, Any, List


class BufferAnalysis:
    """
    Computes proximity risk decay curves for water bodies and environmental buffers.
    """

    @staticmethod
    def analyze_water_proximity_zone(distance_km: float) -> Dict[str, Any]:
        """
        Classifies water proximity into hydrological vulnerability tiers.
        """
        if distance_km < 0.5:
            zone = "Immediate Inundation Zone (0–500m)"
            factor_score = 25
            vulnerability = "Very High"
        elif distance_km < 1.0:
            zone = "High Exposure Riparian Buffer (500m–1km)"
            factor_score = 18
            vulnerability = "High"
        elif distance_km < 3.0:
            zone = "Moderate Riverine Plain (1km–3km)"
            factor_score = 10
            vulnerability = "Moderate"
        elif distance_km < 5.0:
            zone = "Low Impact Drainage Buffer (3km–5km)"
            factor_score = 5
            vulnerability = "Low"
        else:
            zone = "Safe Terrestrial Zone (>5km)"
            factor_score = 0
            vulnerability = "Minimal"

        return {
            "distance_km": round(distance_km, 2),
            "zone_classification": zone,
            "vulnerability_tier": vulnerability,
            "terrain_penalty_score": factor_score
        }

    @staticmethod
    def compute_urban_thermal_buffer(building_count: int, radius_m: float = 2000.0) -> Dict[str, Any]:
        """
        Computes urban heat island (UHI) buffer amplification factor.
        """
        area_km2 = math.pi * ((radius_m / 1000.0) ** 2)
        density = building_count / max(0.1, area_km2)
        if density > 400:
            amplification_c = 2.5
            uhi_tier = "Severe Urban Heat Island"
        elif density > 200:
            amplification_c = 1.5
            uhi_tier = "Moderate Urban Heat Island"
        elif density > 50:
            amplification_c = 0.8
            uhi_tier = "Mild Suburban Warming"
        else:
            amplification_c = 0.0
            uhi_tier = "Rural / Open Baseline"

        return {
            "building_density_km2": round(density, 1),
            "uhi_tier": uhi_tier,
            "estimated_temperature_lift_c": amplification_c
        }
