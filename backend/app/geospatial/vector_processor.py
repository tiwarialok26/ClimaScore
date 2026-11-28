"""
ClimaScore — Geospatial Vector Processor
Handles GeoJSON point-in-polygon tests, bounding boxes, and geometry conversions.
"""
import math
from typing import List, Dict, Any, Tuple, Optional


class VectorProcessor:
    """
    Processes spatial vector geometries (polygons, lines, points).
    """

    @staticmethod
    def point_in_polygon(lat: float, lon: float, polygon: List[Tuple[float, float]]) -> bool:
        """
        Ray casting algorithm for point-in-polygon containment.
        Polygon vertices: [(lat, lon), ...]
        """
        n = len(polygon)
        inside = False
        p1_lat, p1_lon = polygon[0]
        for i in range(1, n + 1):
            p2_lat, p2_lon = polygon[i % n]
            if lon > min(p1_lon, p2_lon):
                if lon <= max(p1_lon, p2_lon):
                    if lat <= max(p1_lat, p2_lat):
                        if p1_lon != p2_lon:
                            lat_inters = (lon - p1_lon) * (p2_lat - p1_lat) / (p2_lon - p1_lon) + p1_lat
                        if p1_lat == p2_lat or lat <= lat_inters:
                            inside = not inside
            p1_lat, p1_lon = p2_lat, p2_lon
        return inside

    @staticmethod
    def calculate_bounding_box(lat: float, lon: float, buffer_km: float) -> Tuple[float, float, float, float]:
        """
        Return (min_lat, min_lon, max_lat, max_lon) for a point with buffer_km.
        """
        lat_delta = buffer_km / 111.0
        lon_delta = buffer_km / (111.0 * math.cos(math.radians(lat)))
        return (
            lat - lat_delta,
            lon - lon_delta,
            lat + lat_delta,
            lon + lon_delta
        )
