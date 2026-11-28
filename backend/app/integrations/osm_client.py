"""
ClimaScore — OpenStreetMap Overpass API Client
Fetches REAL geospatial data: water bodies, rivers, urban land use
for distance-to-water and urban density calculations.
"""
import math
import logging
from typing import Optional, Dict, Any, List, Tuple
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class OSMOverpassClient(BaseAPIClient):
    """Client for OpenStreetMap Overpass API — real geospatial queries."""

    OVERPASS_URL = "https://overpass-api.de/api/interpreter"

    def __init__(self):
        super().__init__(
            name="OpenStreetMap (Overpass API)",
            base_url="https://overpass-api.de",
            timeout=30.0,
            max_retries=2,
            cache_ttl_seconds=86400 * 7,  # 7-day cache for static geo data
            rate_limit_delay=1.0  # respect Overpass rate limits
        )

    async def get_nearest_water_distance(
        self, lat: float, lon: float, radius_m: int = 10000
    ) -> Optional[Dict[str, Any]]:
        """
        Query REAL distance to nearest water body (river, lake, reservoir, stream).
        Returns distance in km and water body metadata.
        """
        query = f"""
[out:json][timeout:25];
(
  way(around:{radius_m},{lat},{lon})[waterway~"river|stream|canal"];
  way(around:{radius_m},{lat},{lon})[natural=water];
  relation(around:{radius_m},{lat},{lon})[waterway~"river|stream"];
  relation(around:{radius_m},{lat},{lon})[natural=water];
);
out center;
"""
        import httpx
        cache_key = self._cache_key(f"water:{lat:.3f}:{lon:.3f}:{radius_m}", {})
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        try:
            self._rate_limit()
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    self.OVERPASS_URL,
                    data={"data": query},
                    headers=self._headers
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            logger.warning(f"[OSM] Overpass query failed: {e}")
            return None

        elements = data.get("elements", [])
        if not elements:
            result = {
                "distance_to_water_km": radius_m / 1000.0,
                "nearest_water_body": None,
                "water_bodies_in_radius": 0,
                "provenance": self.build_provenance(
                    "OpenStreetMap Water Bodies",
                    self.OVERPASS_URL,
                    "Current", f"{radius_m}m search radius",
                    license_info="ODbL (OpenStreetMap contributors)"
                )
            }
            self._set_cached(cache_key, result)
            return result

        min_dist = float("inf")
        nearest_name = None
        nearest_type = None

        for el in elements:
            center = el.get("center", el)
            el_lat = center.get("lat", el.get("lat"))
            el_lon = center.get("lon", el.get("lon"))
            if el_lat is None or el_lon is None:
                continue

            dist = self._haversine(lat, lon, el_lat, el_lon)
            if dist < min_dist:
                min_dist = dist
                tags = el.get("tags", {})
                nearest_name = tags.get("name", tags.get("waterway", tags.get("natural", "water body")))
                nearest_type = tags.get("waterway") or tags.get("water") or tags.get("natural", "water")

        result = {
            "distance_to_water_km": round(min_dist, 2),
            "nearest_water_body": nearest_name,
            "nearest_water_type": nearest_type,
            "water_bodies_in_radius": len(elements),
            "provenance": self.build_provenance(
                "OpenStreetMap Water Bodies",
                self.OVERPASS_URL,
                "Current", f"{radius_m}m search radius",
                license_info="ODbL (OpenStreetMap contributors)"
            )
        }
        self._set_cached(cache_key, result)
        return result

    async def get_urban_density_proxy(
        self, lat: float, lon: float, radius_m: int = 2000
    ) -> Optional[Dict[str, Any]]:
        """
        Estimate urban density using REAL building count in a radius.
        """
        query = f"""
[out:json][timeout:20];
(
  way(around:{radius_m},{lat},{lon})[building];
);
out count;
"""
        cache_key = self._cache_key(f"urban:{lat:.3f}:{lon:.3f}:{radius_m}", {})
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        try:
            import httpx
            self._rate_limit()
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    self.OVERPASS_URL,
                    data={"data": query},
                    headers=self._headers
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            logger.warning(f"[OSM] Urban density query failed: {e}")
            return None

        elements = data.get("elements", [])
        building_count = 0
        for el in elements:
            if el.get("type") == "count":
                tags = el.get("tags", {})
                building_count = int(tags.get("ways", tags.get("total", 0)))
                break

        # Normalize: 0 buildings = 0.1 density, 500+ buildings in 2km = 0.95
        area_km2 = math.pi * (radius_m / 1000.0) ** 2
        density_per_km2 = building_count / max(area_km2, 0.01)
        normalized = min(0.95, max(0.05, density_per_km2 / 500.0))

        result = {
            "urban_density": round(normalized, 3),
            "building_count": building_count,
            "search_radius_m": radius_m,
            "area_km2": round(area_km2, 2),
            "density_per_km2": round(density_per_km2, 1),
            "provenance": self.build_provenance(
                "OpenStreetMap Building Footprints",
                self.OVERPASS_URL,
                "Current", f"{radius_m}m search radius",
                license_info="ODbL (OpenStreetMap contributors)"
            )
        }
        self._set_cached(cache_key, result)
        return result

    @staticmethod
    def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Haversine distance in km."""
        R = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


_client: Optional[OSMOverpassClient] = None


def get_osm_client() -> OSMOverpassClient:
    global _client
    if _client is None:
        _client = OSMOverpassClient()
    return _client
