"""
ClimaScore — Groundwater & Water Stress Feature Engineering
Transforms CGWB observation well measurements, pre/post monsoon fluctuation,
and soil moisture into calibrated water stress features.
"""
from typing import Dict, Any, Optional


class GroundwaterFeatureExtractor:
    """
    Derives water stress indicators from aquifer levels, decline rates, and rainfall deficits.
    """

    @staticmethod
    def extract_features(
        groundwater_level_m: float,
        groundwater_decline_pct: float,
        annual_rainfall_mm: float,
        distance_to_water_km: float,
        stage_of_extraction_pct: Optional[float] = None,
        assessment_category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compute standardized water stress metrics.
        """
        # Depth stress: shallow (<5m) = low, deep (>25m) = very high
        depth_stress = min(100.0, (groundwater_level_m / 35.0) * 100.0)

        # Depletion stress: annual rate of drawdown
        depletion_stress = min(100.0, (groundwater_decline_pct / 25.0) * 100.0)

        # Rainfall recharge deficit
        normal_recharge_threshold = 900.0
        recharge_deficit = max(0.0, (normal_recharge_threshold - annual_rainfall_mm) / normal_recharge_threshold)

        # Categorical penalty based on CGWB 2024 category
        cat_penalty = 0.0
        if assessment_category:
            c = assessment_category.lower()
            if "over-exploited" in c:
                cat_penalty = 25.0
            elif "critical" in c:
                cat_penalty = 15.0
            elif "semi-critical" in c:
                cat_penalty = 8.0

        composite_water_stress = (
            0.40 * depth_stress +
            0.35 * depletion_stress +
            0.15 * (recharge_deficit * 100.0) +
            0.10 * cat_penalty
        )
        composite_water_stress = max(0.0, min(100.0, composite_water_stress))

        return {
            "groundwater_level_m": round(groundwater_level_m, 2),
            "groundwater_decline_pct": round(groundwater_decline_pct, 1),
            "depth_stress_index": round(depth_stress, 1),
            "depletion_stress_index": round(depletion_stress, 1),
            "recharge_deficit_ratio": round(recharge_deficit, 3),
            "stage_of_extraction_pct": stage_of_extraction_pct,
            "cgwb_assessment_category": assessment_category or "Semi-Critical",
            "composite_water_stress_score": round(composite_water_stress, 1)
        }
