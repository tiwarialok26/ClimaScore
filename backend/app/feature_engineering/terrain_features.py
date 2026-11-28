"""
ClimaScore — Terrain Vulnerability Feature Engineering
Processes digital elevation, micro-slope drainage, coastal proximity,
and topographical stability indicators.
"""
from typing import Dict, Any, Optional
import math


class TerrainFeatureExtractor:
    """
    Derives terrain vulnerability and topographical drainage indicators.
    """

    @staticmethod
    def extract_features(
        elevation_m: float,
        slope_deg: float,
        distance_to_water_km: float,
        urban_density: float
    ) -> Dict[str, Any]:
        """
        Compute terrain risk index (0-100).
        Flat land (<0.5°) = drainage pooling risk.
        Steep slopes (>15°) = erosion/landslide risk.
        Low elevation (<10m) = coastal/river plain flood vulnerability.
        """
        # Lowland coastal vulnerability
        if elevation_m < 10.0:
            elev_score = 30.0
        elif elevation_m < 30.0:
            elev_score = 20.0
        elif elevation_m < 100.0:
            elev_score = 10.0
        else:
            elev_score = 3.0

        # Slope drainage characteristics
        if slope_deg < 0.5:
            slope_score = 25.0  # pooling / flat depression
        elif slope_deg > 18.0:
            slope_score = 22.0  # steep landslide
        elif slope_deg > 8.0:
            slope_score = 12.0
        else:
            slope_score = 5.0  # gentle optimal drainage (1-5 deg)

        # Proximity to water body
        if distance_to_water_km < 1.0:
            proximity_score = 25.0
        elif distance_to_water_km < 2.5:
            proximity_score = 15.0
        elif distance_to_water_km < 5.0:
            proximity_score = 8.0
        else:
            proximity_score = 2.0

        # Urban impervious surface coverage
        impervious_score = urban_density * 20.0

        composite_terrain = min(100.0, elev_score + slope_score + proximity_score + impervious_score)

        return {
            "elevation_m": round(elevation_m, 1),
            "slope_deg": round(slope_deg, 2),
            "distance_to_water_km": round(distance_to_water_km, 2),
            "urban_density": round(urban_density, 3),
            "elevation_penalty": elev_score,
            "slope_penalty": slope_score,
            "water_proximity_penalty": proximity_score,
            "composite_terrain_risk_score": round(composite_terrain, 1)
        }
