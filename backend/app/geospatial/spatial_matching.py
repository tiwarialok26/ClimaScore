"""
ClimaScore — Spatial Matching Engine
Performs nearest-neighbor station matching for IMD meteorological stations
and CGWB groundwater monitoring wells using the Haversine metric.
"""
import math
from typing import List, Dict, Any, Tuple, Optional


class SpatialMatchingEngine:
    """
    Matches user coordinates to nearest official monitoring stations.
    """

    @staticmethod
    def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate great-circle distance between two points on the Earth."""
        R = 6371.0  # Earth radius in kilometers
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (math.sin(delta_phi / 2.0) ** 2 +
             math.cos(phi1) * math.cos(phi2) *
             math.sin(delta_lambda / 2.0) ** 2)
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return round(R * c, 3)

    @classmethod
    def find_nearest_station(
        cls,
        target_lat: float,
        target_lon: float,
        stations: List[Dict[str, Any]],
        max_distance_km: float = 100.0
    ) -> Optional[Dict[str, Any]]:
        """
        Find nearest monitoring station from a list of station dicts with 'latitude' & 'longitude'.
        """
        if not stations:
            return None

        best_station = None
        min_dist = float("inf")

        for station in stations:
            s_lat = station.get("latitude")
            s_lon = station.get("longitude")
            if s_lat is None or s_lon is None:
                continue

            dist = cls.haversine_km(target_lat, target_lon, float(s_lat), float(s_lon))
            if dist < min_dist and dist <= max_distance_km:
                min_dist = dist
                best_station = {**station, "distance_to_station_km": dist}

        return best_station
