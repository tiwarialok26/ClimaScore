"""
ClimaScore — Base API Client
Common HTTP client with caching, retry, rate limiting, and provenance tracking.
"""
import os
import json
import time
import hashlib
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import httpx

logger = logging.getLogger(__name__)

CACHE_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "cache"
RAW_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "processed"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


class BaseAPIClient:
    """Base HTTP client with caching, retry with exponential backoff, and provenance."""

    def __init__(self, name: str, base_url: str, timeout: float = 30.0,
                 max_retries: int = 3, cache_ttl_seconds: int = 3600,
                 rate_limit_delay: float = 0.5):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.cache_ttl = cache_ttl_seconds
        self.rate_limit_delay = rate_limit_delay
        self._last_request_time = 0.0
        self._headers = {"User-Agent": f"ClimaScore/2.0 ({name} Integration Client)"}
        self._source_cache_dir = CACHE_DIR / name.lower().replace(" ", "_")
        self._source_cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_key(self, url: str, params: Optional[Dict] = None) -> str:
        raw = f"{url}:{json.dumps(params or {}, sort_keys=True)}"
        return hashlib.sha256(raw.encode()).hexdigest()[:24]

    def _get_cached(self, key: str) -> Optional[Any]:
        cache_file = self._source_cache_dir / f"{key}.json"
        if cache_file.exists():
            try:
                data = json.loads(cache_file.read_text(encoding="utf-8"))
                if time.time() - data.get("_cached_at", 0) < self.cache_ttl:
                    return data.get("payload")
            except Exception:
                pass
        return None

    def _set_cached(self, key: str, payload: Any):
        cache_file = self._source_cache_dir / f"{key}.json"
        try:
            cache_file.write_text(json.dumps({
                "payload": payload,
                "_cached_at": time.time(),
                "_source": self.name
            }, default=str), encoding="utf-8")
        except Exception as e:
            logger.warning(f"[{self.name}] Cache write failed: {e}")

    def _rate_limit(self):
        elapsed = time.time() - self._last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self._last_request_time = time.time()

    async def _request(self, method: str, url: str, params: Optional[Dict] = None,
                       json_body: Optional[Dict] = None, headers: Optional[Dict] = None,
                       use_cache: bool = True) -> Optional[Dict]:
        full_url = url if url.startswith("http") else f"{self.base_url}{url}"
        cache_key = self._cache_key(full_url, params)

        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                logger.debug(f"[{self.name}] Cache hit: {cache_key}")
                return cached

        merged_headers = {**self._headers, **(headers or {})}
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            self._rate_limit()
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    if method.upper() == "GET":
                        resp = await client.get(full_url, params=params, headers=merged_headers)
                    elif method.upper() == "POST":
                        resp = await client.post(full_url, params=params, json=json_body, headers=merged_headers)
                    else:
                        resp = await client.request(method, full_url, params=params, headers=merged_headers)

                    resp.raise_for_status()
                    data = resp.json()

                    if use_cache:
                        self._set_cached(cache_key, data)
                    return data

            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code in (429, 503):
                    wait = (2 ** attempt) + 0.5
                    logger.warning(f"[{self.name}] Rate limited (attempt {attempt}), retrying in {wait:.1f}s")
                    await self._async_sleep(wait)
                elif e.response.status_code >= 500:
                    wait = 2 ** attempt
                    logger.warning(f"[{self.name}] Server error {e.response.status_code} (attempt {attempt})")
                    await self._async_sleep(wait)
                else:
                    logger.error(f"[{self.name}] HTTP {e.response.status_code}: {e}")
                    break

            except (httpx.ConnectError, httpx.ReadTimeout, httpx.ConnectTimeout) as e:
                last_error = e
                wait = 2 ** attempt
                logger.warning(f"[{self.name}] Connection error (attempt {attempt}): {e}")
                await self._async_sleep(wait)

            except Exception as e:
                last_error = e
                logger.error(f"[{self.name}] Unexpected error: {e}")
                break

        logger.error(f"[{self.name}] All {self.max_retries} retries exhausted. Last error: {last_error}")
        return None

    @staticmethod
    async def _async_sleep(seconds: float):
        import asyncio
        await asyncio.sleep(seconds)

    def build_provenance(self, dataset_name: str, endpoint: str,
                         observation_period: str = "",
                         spatial_resolution: str = "",
                         crs: str = "WGS84 (EPSG:4326)",
                         license_info: str = "") -> Dict[str, str]:
        return {
            "organization": self.name,
            "dataset_name": dataset_name,
            "api_endpoint": endpoint,
            "retrieval_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "observation_period": observation_period,
            "spatial_resolution": spatial_resolution,
            "coordinate_reference_system": crs,
            "license": license_info
        }
