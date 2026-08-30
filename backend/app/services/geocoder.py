"""
ClimaScore — Geocoding Service
Abstraction for location search with Nominatim adapter and local fallback.
"""
import httpx
import asyncio
from typing import List, Optional
from ..models.schemas import LocationResult, DataStatus
from ..data.seed_data import DEMO_LOCATIONS


class GeocoderService:
    """Geocoding abstraction with fallback to demo data."""

    def __init__(self, nominatim_url: str = "https://nominatim.openstreetmap.org"):
        self.nominatim_url = nominatim_url
        self._cache: dict = {}

    async def search(self, query: str, search_type: str = "auto") -> List[LocationResult]:
        """Search for locations — tries demo data first, then Nominatim."""
        query_lower = query.strip().lower()

        # Check demo locations first
        demo_results = self._search_demo(query_lower, search_type)
        if demo_results:
            return demo_results

        # Try Nominatim for non-demo queries
        try:
            return await self._search_nominatim(query, search_type)
        except Exception:
            # Return empty if geocoding fails — never crash
            return []

    def _search_demo(self, query: str, search_type: str) -> List[LocationResult]:
        """Search through demo/seed locations."""
        results = []
        for loc in DEMO_LOCATIONS:
            match = False
            if search_type in ("auto", "pincode") and loc["pin_code"] == query:
                match = True
            if search_type in ("auto", "address"):
                if (query in loc["name"].lower() or
                    query in loc.get("state", "").lower() or
                    query in loc.get("district", "").lower() or
                    query in loc.get("name_hi", "").lower()):
                    match = True

            if match:
                results.append(LocationResult(
                    id=loc["id"],
                    name=loc["name"],
                    name_hi=loc.get("name_hi"),
                    pin_code=loc.get("pin_code"),
                    latitude=loc["latitude"],
                    longitude=loc["longitude"],
                    state=loc.get("state"),
                    state_hi=loc.get("state_hi"),
                    district=loc.get("district"),
                    district_hi=loc.get("district_hi"),
                    source=DataStatus.DEMO
                ))
        return results

    async def _search_nominatim(self, query: str, search_type: str) -> List[LocationResult]:
        """Search using OpenStreetMap Nominatim — user-triggered only."""
        cache_key = f"{query}:{search_type}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        params = {
            "q": f"{query}, India",
            "format": "json",
            "limit": 5,
            "countrycodes": "in",
            "addressdetails": 1
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{self.nominatim_url}/search",
                params=params,
                headers={"User-Agent": "ClimaScore/1.0 (hackathon prototype)"}
            )
            response.raise_for_status()
            data = response.json()

        results = []
        for item in data:
            addr = item.get("address", {})
            results.append(LocationResult(
                id=f"osm-{item.get('osm_id', '')}",
                name=item.get("display_name", "").split(",")[0],
                pin_code=addr.get("postcode"),
                latitude=float(item["lat"]),
                longitude=float(item["lon"]),
                state=addr.get("state"),
                district=addr.get("county") or addr.get("city"),
                source=DataStatus.LIVE
            ))

        # Cache results
        self._cache[cache_key] = results
        # Rate limiting — respect Nominatim
        await asyncio.sleep(1)
        return results

    def get_demo_locations(self) -> List[LocationResult]:
        """Return all demo locations."""
        return [
            LocationResult(
                id=loc["id"],
                name=loc["name"],
                name_hi=loc.get("name_hi"),
                pin_code=loc.get("pin_code"),
                latitude=loc["latitude"],
                longitude=loc["longitude"],
                state=loc.get("state"),
                state_hi=loc.get("state_hi"),
                district=loc.get("district"),
                district_hi=loc.get("district_hi"),
                source=DataStatus.DEMO
            )
            for loc in DEMO_LOCATIONS
        ]

    def find_nearest_demo(self, lat: float, lon: float) -> Optional[dict]:
        """Find nearest demo location by coordinates."""
        min_dist = float('inf')
        nearest = None
        for loc in DEMO_LOCATIONS:
            dist = ((loc["latitude"] - lat) ** 2 + (loc["longitude"] - lon) ** 2) ** 0.5
            if dist < min_dist:
                min_dist = dist
                nearest = loc
        return nearest
