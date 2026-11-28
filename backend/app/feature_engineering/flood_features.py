"""
ClimaScore — Flood Feature Engineering
Computes flood exposure index, extreme rainfall recurrence, river proximity coupling,
and drainage lag indicators from real meteorological and geospatial observations.
"""
from typing import Dict, Any, Optional
import math


class FloodFeatureExtractor:
    """
    Derives flood indicators from rainfall, river discharge, elevation, and proximity.
    """

    @staticmethod
    def extract_features(
        annual_rainfall_mm: float,
        flood_events_5yr: int,
        heavy_rain_days_yr: int,
        distance_to_water_km: float,
        elevation_m: float,
        river_discharge_avg_m3s: Optional[float] = None,
        basin_flood_prone: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate engineered flood features.
        """
        # Rainfall excess index
        rainfall_excess = max(0.0, annual_rainfall_mm - 1000.0) / 1000.0

        # Elevation vulnerability (coastal/lowland multiplier)
        if elevation_m < 15.0:
            elevation_vulnerability = 1.0 - (elevation_m / 15.0)
        else:
            elevation_vulnerability = 0.0

        # Proximity factor
        proximity_factor = math.exp(-0.5 * distance_to_water_km)

        # Coupled compound index (0-100)
        compound_risk = (
            0.35 * min(100.0, (annual_rainfall_mm / 2500.0) * 100.0) +
            0.25 * min(100.0, flood_events_5yr * 15.0) +
            0.20 * min(100.0, heavy_rain_days_yr * 2.5) +
            0.20 * (proximity_factor * 100.0)
        )
        if elevation_m < 10.0:
            compound_risk += 10.0
        if basin_flood_prone:
            compound_risk += 5.0

        compound_risk = max(0.0, min(100.0, compound_risk))

        return {
            "annual_rainfall_mm": round(annual_rainfall_mm, 1),
            "flood_events_5yr": flood_events_5yr,
            "heavy_rain_days_yr": heavy_rain_days_yr,
            "distance_to_water_km": round(distance_to_water_km, 2),
            "elevation_m": round(elevation_m, 1),
            "rainfall_excess_index": round(rainfall_excess, 3),
            "elevation_vulnerability": round(elevation_vulnerability, 3),
            "water_proximity_factor": round(proximity_factor, 3),
            "compound_flood_risk_score": round(compound_risk, 1)
        }
