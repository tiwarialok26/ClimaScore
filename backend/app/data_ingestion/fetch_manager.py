"""
ClimaScore — Central Data Fetch Manager
Coordinates fetching from Bhuvan, NRSC, IMD, CGWB, India-WRIS, Open-Meteo, Elevation,
and OSM. Saves raw and processed data layers and tracks provenance.
"""
import os
import json
import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Tuple

from ..integrations.open_meteo_client import get_open_meteo_client
from ..integrations.elevation_client import get_elevation_client
from ..integrations.osm_client import get_osm_client
from ..integrations.bhuvan_client import get_bhuvan_client
from ..integrations.nrsc_client import get_nrsc_client
from ..integrations.imd_client import get_imd_client
from ..integrations.cgwb_client import get_cgwb_client
from ..integrations.india_wris_client import get_india_wris_client

from .source_validator import SourceValidator
from .retry_manager import get_retry_manager

logger = logging.getLogger(__name__)

RAW_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "processed"


class DataFetchManager:
    """
    Central coordinator for multi-agency real data ingestion.
    """

    def __init__(self):
        self.validator = SourceValidator()
        self.retry_mgr = get_retry_manager()
        self._open_meteo = get_open_meteo_client()
        self._elevation = get_elevation_client()
        self._osm = get_osm_client()
        self._bhuvan = get_bhuvan_client()
        self._nrsc = get_nrsc_client()
        self._imd = get_imd_client()
        self._cgwb = get_cgwb_client()
        self._wris = get_india_wris_client()

    async def fetch_comprehensive_location_data(
        self,
        lat: float,
        lon: float,
        district_name: Optional[str] = None,
        state_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Fetch real meteorological, hydrological, topographical, and groundwater observations.
        Saves raw records and returns verified feature bundle with complete provenance.
        """
        valid, msg = self.validator.validate_coordinates(lat, lon)
        if not valid:
            raise ValueError(msg)

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        loc_key = f"{round(lat, 4)}_{round(lon, 4)}"

        # 1. Fetch Open-Meteo ERA5 Reanalysis
        meteo_data = await self._open_meteo.get_historical_climate(lat, lon)
        flood_data = await self._open_meteo.get_flood_data(lat, lon)
        soil_data = await self._open_meteo.get_soil_moisture(lat, lon)

        # 2. Fetch Elevation & OSM
        elev_data = await self._elevation.get_elevation(lat, lon)
        water_data = await self._osm.get_nearest_water_distance(lat, lon)
        urban_data = await self._osm.get_urban_density_proxy(lat, lon)

        # 3. Fetch Government Contextual Data (IMD, CGWB, NRSC, WRIS, Bhuvan)
        d_name = district_name or "General Region"
        s_name = state_name or "General State"

        imd_normals = self._imd.get_district_climate_normals(d_name)
        cgwb_assessment = self._cgwb.get_groundwater_assessment(d_name)
        nrsc_flood = self._nrsc.get_state_flood_vulnerability(s_name)
        wris_basin = self._wris.match_basin_by_coordinates(lat, lon)
        bhuvan_cartodem = await self._bhuvan.query_cartodem_elevation_metadata(lat, lon)

        raw_bundle = {
            "coordinate": {"latitude": lat, "longitude": lon},
            "district": d_name,
            "state": s_name,
            "fetched_at": timestamp,
            "sources": {
                "open_meteo_era5": meteo_data,
                "glofas_flood": flood_data,
                "soil_moisture": soil_data,
                "elevation": elev_data,
                "osm_water": water_data,
                "osm_urban": urban_data,
                "imd_normals": imd_normals,
                "cgwb_groundwater": cgwb_assessment,
                "nrsc_flood": nrsc_flood,
                "india_wris_basin": wris_basin,
                "bhuvan_cartodem": bhuvan_cartodem
            }
        }

        # Save to RAW data directory (immutable)
        raw_file = RAW_DIR / f"raw_climate_{loc_key}_{timestamp}.json"
        try:
            raw_file.write_text(json.dumps(raw_bundle, default=str, indent=2), encoding="utf-8")
        except Exception as e:
            logger.warning(f"Could not write raw data file: {e}")

        return raw_bundle


_fetch_manager: Optional[DataFetchManager] = None

def get_fetch_manager() -> DataFetchManager:
    global _fetch_manager
    if _fetch_manager is None:
        _fetch_manager = DataFetchManager()
    return _fetch_manager
