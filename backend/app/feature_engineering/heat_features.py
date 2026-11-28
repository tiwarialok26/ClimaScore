"""
ClimaScore — Extreme Heat Feature Engineering
Processes temperature observations, heatwave days, Land Surface Temperature (LST),
and Urban Heat Island (UHI) density couplings.
"""
from typing import Dict, Any, Optional


class HeatFeatureExtractor:
    """
    Derives heat risk and thermal exposure indicators.
    """

    @staticmethod
    def extract_features(
        avg_temperature_c: float,
        extreme_heat_days_yr: int,
        lst_c: float,
        ndvi: float,
        urban_density: float,
        max_temperature_c: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Compute standardized heat exposure metrics.
        """
        # Temperature anomaly above human thermal comfort baseline (25°C)
        temp_anomaly = max(0.0, avg_temperature_c - 25.0)

        # Heatwave frequency index (days > 40°C per year)
        heatwave_index = min(100.0, (extreme_heat_days_yr / 60.0) * 100.0)

        # Vegetation cooling deficit: low NDVI (<0.2) means minimal evaporative cooling
        cooling_deficit = max(0.0, 0.6 - ndvi) / 0.6

        # Urban thermal mass amplification
        urban_thermal_factor = urban_density * 1.5

        # Composite heat risk (0-100)
        composite_heat = (
            0.30 * min(100.0, (temp_anomaly / 8.0) * 100.0) +
            0.30 * heatwave_index +
            0.20 * min(100.0, (max(0.0, lst_c - 30.0) / 18.0) * 100.0) +
            0.10 * (cooling_deficit * 100.0) +
            0.10 * (urban_thermal_factor * 50.0)
        )
        composite_heat = max(0.0, min(100.0, composite_heat))

        return {
            "avg_temperature_c": round(avg_temperature_c, 1),
            "extreme_heat_days_yr": extreme_heat_days_yr,
            "lst_c": round(lst_c, 1),
            "ndvi": round(ndvi, 3),
            "urban_density": round(urban_density, 3),
            "thermal_anomaly_c": round(temp_anomaly, 2),
            "vegetation_cooling_deficit": round(cooling_deficit, 3),
            "composite_heat_risk_score": round(composite_heat, 1)
        }
