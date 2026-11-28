"""
ClimaScore — Open-Meteo Integration Client
Provides REAL historical climate data (temperature, precipitation, soil moisture)
and flood risk (river discharge) via the Open-Meteo public API.
No API key required. Data sourced from ERA5/ERA5-Land reanalysis (1940–present).
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class OpenMeteoClient(BaseAPIClient):
    """Client for Open-Meteo Historical Weather, Forecast, Flood, and Elevation APIs."""

    ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
    FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
    FLOOD_URL = "https://flood-api.open-meteo.com/v1/flood"
    ELEVATION_URL = "https://api.open-meteo.com/v1/elevation"

    def __init__(self):
        super().__init__(
            name="Open-Meteo (ERA5 Reanalysis)",
            base_url="https://api.open-meteo.com",
            timeout=30.0,
            max_retries=3,
            cache_ttl_seconds=86400,  # 24h cache for historical data
            rate_limit_delay=0.3
        )

    async def get_historical_climate(
        self, lat: float, lon: float,
        start_date: str = "2019-01-01",
        end_date: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch REAL historical daily climate data from ERA5 reanalysis.
        Returns: annual rainfall, temperature stats, extreme heat days, etc.
        """
        if end_date is None:
            end_date = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")

        params = {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "start_date": start_date,
            "end_date": end_date,
            "daily": ",".join([
                "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
                "precipitation_sum", "rain_sum",
                "et0_fao_evapotranspiration",
                "wind_speed_10m_max"
            ]),
            "timezone": "auto"
        }

        data = await self._request("GET", self.ARCHIVE_URL, params=params)
        if data is None or "daily" not in data:
            logger.warning(f"[Open-Meteo] No historical data for ({lat}, {lon})")
            return None

        daily = data["daily"]
        provenance = self.build_provenance(
            dataset_name="ERA5/ERA5-Land Historical Reanalysis",
            endpoint=self.ARCHIVE_URL,
            observation_period=f"{start_date} to {end_date}",
            spatial_resolution="0.25° (~25km) ERA5 / 0.1° (~11km) ERA5-Land",
            license_info="Open-Meteo Free Tier (CC BY 4.0, Copernicus C3S ERA5)"
        )

        return {
            "raw_daily": daily,
            "metadata": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "elevation": data.get("elevation"),
                "timezone": data.get("timezone"),
                "utc_offset_seconds": data.get("utc_offset_seconds"),
                "start_date": start_date,
                "end_date": end_date,
                "total_days": len(daily.get("time", [])),
            },
            "provenance": provenance
        }

    async def get_elevation(self, lat: float, lon: float) -> Optional[float]:
        """Get real elevation from Copernicus DEM via Open-Meteo."""
        params = {"latitude": round(lat, 4), "longitude": round(lon, 4)}
        data = await self._request("GET", self.ELEVATION_URL, params=params)
        if data and "elevation" in data:
            elev = data["elevation"]
            return elev[0] if isinstance(elev, list) else elev
        return None

    async def get_flood_data(
        self, lat: float, lon: float,
        past_days: int = 30, forecast_days: int = 7
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch REAL river discharge data from GloFAS (ECMWF) for flood risk assessment.
        """
        params = {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "daily": "river_discharge,river_discharge_max,river_discharge_min",
            "past_days": past_days,
            "forecast_days": forecast_days
        }

        data = await self._request("GET", self.FLOOD_URL, params=params)
        if data is None or "daily" not in data:
            return None

        provenance = self.build_provenance(
            dataset_name="GloFAS River Discharge (ECMWF)",
            endpoint=self.FLOOD_URL,
            observation_period=f"Past {past_days} days + {forecast_days} day forecast",
            spatial_resolution="~5km (0.05°)",
            license_info="Open-Meteo Free Tier (ECMWF GloFAS)"
        )

        return {
            "daily": data["daily"],
            "metadata": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
            },
            "provenance": provenance
        }

    async def get_current_weather(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """Fetch current weather conditions and 7-day forecast."""
        params = {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "current": "temperature_2m,relative_humidity_2m,precipitation,rain,wind_speed_10m",
            "daily": ",".join([
                "temperature_2m_max", "temperature_2m_min",
                "precipitation_sum", "rain_sum",
                "wind_speed_10m_max", "uv_index_max"
            ]),
            "timezone": "auto",
            "forecast_days": 7
        }

        data = await self._request("GET", self.FORECAST_URL, params=params,
                                   use_cache=False)  # always fresh for current
        if data is None:
            return None

        return {
            "current": data.get("current", {}),
            "daily_forecast": data.get("daily", {}),
            "metadata": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "elevation": data.get("elevation"),
                "timezone": data.get("timezone"),
            },
            "provenance": self.build_provenance(
                dataset_name="Open-Meteo Weather Forecast",
                endpoint=self.FORECAST_URL,
                observation_period="Current + 7-day forecast",
                spatial_resolution="0.25° (~25km)",
                license_info="Open-Meteo Free Tier (DWD ICON, GFS, ECMWF)"
            )
        }

    async def get_soil_moisture(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """Fetch current and recent soil moisture data for groundwater proxy."""
        params = {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "hourly": "soil_moisture_0_to_7cm,soil_moisture_7_to_28cm,soil_moisture_28_to_100cm",
            "past_days": 7,
            "forecast_days": 1,
            "timezone": "auto"
        }

        data = await self._request("GET", self.FORECAST_URL, params=params)
        if data is None or "hourly" not in data:
            return None

        return {
            "hourly": data["hourly"],
            "metadata": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
            },
            "provenance": self.build_provenance(
                dataset_name="ERA5-Land Soil Moisture",
                endpoint=self.FORECAST_URL,
                observation_period="Past 7 days + 1 day",
                spatial_resolution="0.1° (~11km)",
                license_info="Open-Meteo Free Tier (ERA5-Land)"
            )
        }


# Singleton
_client: Optional[OpenMeteoClient] = None


def get_open_meteo_client() -> OpenMeteoClient:
    global _client
    if _client is None:
        _client = OpenMeteoClient()
    return _client
