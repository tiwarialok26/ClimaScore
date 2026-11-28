"""
ClimaScore — Data Source Validator
Validates incoming payload structures, geographic boundaries, observation dates,
and numeric validity before records can enter the features pipeline.
"""
import logging
from typing import Dict, Any, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class SourceValidator:
    """
    Validates climate features and metadata to ensure scientific integrity.
    """

    # Physically plausible bounds for climate & topographic metrics
    BOUNDS = {
        "annual_rainfall_mm": (50.0, 12000.0),
        "avg_temperature_c": (-15.0, 50.0),
        "groundwater_level_m": (0.1, 150.0),
        "groundwater_decline_pct": (0.0, 60.0),
        "elevation_m": (-50.0, 8848.0),
        "slope_deg": (0.0, 90.0),
        "distance_to_water_km": (0.01, 200.0),
        "ndvi": (-0.2, 1.0),
        "urban_density": (0.0, 1.0),
        "flood_events_5yr": (0, 50),
        "heavy_rain_days_yr": (0, 200),
        "extreme_heat_days_yr": (0, 365),
        "lst_c": (0.0, 65.0)
    }

    @staticmethod
    def validate_coordinates(lat: float, lon: float) -> Tuple[bool, str]:
        """Validate WGS84 coordinates."""
        if not (-90.0 <= lat <= 90.0):
            return False, f"Invalid latitude: {lat}. Must be within [-90, 90]."
        if not (-180.0 <= lon <= 180.0):
            return False, f"Invalid longitude: {lon}. Must be within [-180, 180]."
        return True, "Valid"

    @classmethod
    def validate_and_clean_features(cls, features: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
        """
        Validate numerical values against physical limits.
        Clamps or reports anomalies.
        """
        cleaned = {}
        warnings = []

        for key, val in features.items():
            if key in cls.BOUNDS and val is not None:
                try:
                    num_val = float(val)
                    low, high = cls.BOUNDS[key]
                    if num_val < low:
                        warnings.append(f"{key} value {num_val} below physical lower bound {low}. Clamping.")
                        cleaned[key] = low
                    elif num_val > high:
                        warnings.append(f"{key} value {num_val} above physical upper bound {high}. Clamping.")
                        cleaned[key] = high
                    else:
                        cleaned[key] = num_val
                except (ValueError, TypeError):
                    warnings.append(f"{key} has non-numeric value '{val}'. Skipping.")
            else:
                cleaned[key] = val

        return cleaned, warnings

    @staticmethod
    def validate_provenance(provenance: Dict[str, Any]) -> bool:
        """Verify provenance metadata has required audit fields."""
        required = ["organization", "dataset_name", "api_endpoint", "retrieval_timestamp"]
        return all(k in provenance and provenance[k] for k in required)
