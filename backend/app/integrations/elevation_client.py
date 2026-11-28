"""
ClimaScore — Open-Elevation Client
Fetches REAL elevation data for terrain risk analysis.
Uses Open-Elevation API (backed by SRTM/Copernicus DEM data).
Falls back to Open-Meteo elevation endpoint.
"""
import logging
from typing import Optional, Dict, Any
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class OpenElevationClient(BaseAPIClient):
    """Client for Open-Elevation API — real SRTM/Copernicus DEM elevation data."""

    OPEN_ELEV_URL = "https://api.open-elevation.com/api/v1/lookup"
    OPEN_METEO_ELEV_URL = "https://api.open-meteo.com/v1/elevation"

    def __init__(self):
        super().__init__(
            name="Open-Elevation (SRTM/Copernicus DEM)",
            base_url="https://api.open-elevation.com",
            timeout=15.0,
            max_retries=2,
            cache_ttl_seconds=86400 * 30,  # 30-day cache — elevation doesn't change
            rate_limit_delay=0.3
        )

    async def get_elevation(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get REAL elevation in meters for a coordinate.
        Tries Open-Elevation first, falls back to Open-Meteo.
        """
        # Try Open-Elevation (SRTM 30m/90m)
        try:
            result = await self._request(
                "GET", self.OPEN_ELEV_URL,
                params={"locations": f"{lat},{lon}"}
            )
            if result and "results" in result and len(result["results"]) > 0:
                elev = result["results"][0].get("elevation")
                if elev is not None:
                    return {
                        "elevation_m": round(float(elev), 1),
                        "source": "Open-Elevation API (SRTM DEM)",
                        "provenance": self.build_provenance(
                            "SRTM Digital Elevation Model",
                            self.OPEN_ELEV_URL,
                            "2000 (SRTM mission)", "30m / 90m",
                            license_info="Public Domain (NASA SRTM)"
                        )
                    }
        except Exception as e:
            logger.debug(f"[Open-Elevation] Primary failed: {e}")

        # Fallback: Open-Meteo (Copernicus DEM 90m)
        try:
            result = await self._request(
                "GET", self.OPEN_METEO_ELEV_URL,
                params={"latitude": lat, "longitude": lon}
            )
            if result and "elevation" in result:
                elev = result["elevation"]
                elev_val = elev[0] if isinstance(elev, list) else elev
                if elev_val is not None:
                    return {
                        "elevation_m": round(float(elev_val), 1),
                        "source": "Open-Meteo Elevation API (Copernicus DEM GLO-90)",
                        "provenance": self.build_provenance(
                            "Copernicus DEM GLO-90",
                            self.OPEN_METEO_ELEV_URL,
                            "2021 (Copernicus)", "90m",
                            license_info="Copernicus DEM — Free for use"
                        )
                    }
        except Exception as e:
            logger.debug(f"[Open-Meteo Elevation] Fallback failed: {e}")

        return None


_client: Optional[OpenElevationClient] = None


def get_elevation_client() -> OpenElevationClient:
    global _client
    if _client is None:
        _client = OpenElevationClient()
    return _client
