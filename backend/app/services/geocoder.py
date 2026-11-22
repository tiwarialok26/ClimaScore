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
        """Search using OpenStreetMap Nominatim — supports global and Indian queries."""
        cache_key = f"{query}:{search_type}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        is_indian_pin = query.strip().isdigit() and len(query.strip()) == 6
        params: dict = {
            "q": query if not is_indian_pin else f"{query}, India",
            "format": "json",
            "limit": 6,
            "addressdetails": 1
        }
        if is_indian_pin:
            params["countrycodes"] = "in"

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{self.nominatim_url}/search",
                params=params,
                headers={"User-Agent": "ClimaScore/1.0 (Climate Risk Intelligence Platform)"}
            )
            response.raise_for_status()
            data = response.json()

        results = []
        for item in data:
            addr = item.get("address", {})
            city_name = addr.get("city") or addr.get("town") or addr.get("municipality") or addr.get("county") or addr.get("state") or ""
            country_name = addr.get("country", "")
            display_primary = item.get("display_name", "").split(",")[0]
            if city_name and city_name.lower() not in display_primary.lower():
                full_display = f"{display_primary}, {city_name}"
            elif country_name and country_name.lower() not in display_primary.lower():
                full_display = f"{display_primary}, {country_name}"
            else:
                full_display = display_primary

            results.append(LocationResult(
                id=f"osm-{item.get('osm_id', '')}",
                name=full_display,
                pin_code=addr.get("postcode"),
                latitude=float(item["lat"]),
                longitude=float(item["lon"]),
                state=addr.get("state") or country_name,
                district=addr.get("county") or addr.get("city") or addr.get("state"),
                source=DataStatus.LIVE
            ))

        # Cache results
        self._cache[cache_key] = results
        # Rate limiting — respect Nominatim
        await asyncio.sleep(0.5)
        return results

    async def reverse_geocode(self, lat: float, lon: float) -> Optional[LocationResult]:
        """Reverse geocode coordinates anywhere in the world."""
        cache_key = f"rev:{lat:.4f}:{lon:.4f}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        try:
            params = {
                "lat": lat,
                "lon": lon,
                "format": "json",
                "zoom": 18,
                "addressdetails": 1
            }
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.nominatim_url}/reverse",
                    params=params,
                    headers={"User-Agent": "ClimaScore/1.0 (Climate Risk Intelligence Platform)"}
                )
                response.raise_for_status()
                data = response.json()

            addr = data.get("address", {})
            suburb = addr.get("suburb") or addr.get("neighbourhood") or addr.get("residential") or addr.get("village") or addr.get("road")
            city = addr.get("city") or addr.get("town") or addr.get("municipality") or addr.get("county") or ""
            country = addr.get("country", "")
            name = f"{suburb}, {city}" if (suburb and city) else (suburb or city or country or f"Coordinates ({lat:.3f}, {lon:.3f})")

            result = LocationResult(
                id=f"rev-{lat:.4f}-{lon:.4f}",
                name=name,
                pin_code=addr.get("postcode"),
                latitude=lat,
                longitude=lon,
                state=addr.get("state") or country,
                district=city or addr.get("state"),
                source=DataStatus.LIVE
            )
            self._cache[cache_key] = result
            return result
        except Exception:
            return None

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
