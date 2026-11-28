"""
ClimaScore — Data Ingestion Scheduler
Manages background periodic data cache refreshes and incremental ingestion.
"""
import asyncio
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class IngestionScheduler:
    """
    Periodic job scheduler for cache revalidation and incremental sync.
    """

    def __init__(self, refresh_interval_hours: int = 24):
        self.interval = refresh_interval_hours * 3600
        self._running = False
        self._task: Optional[asyncio.Task] = None

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        logger.info(f"IngestionScheduler started with interval {self.interval}s")

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("IngestionScheduler stopped")

    async def _run_loop(self):
        while self._running:
            try:
                await asyncio.sleep(self.interval)
                logger.info("Running scheduled data freshness check...")
                # Incremental cache updates can occur here
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                await asyncio.sleep(60)


_scheduler: Optional[IngestionScheduler] = None

def get_ingestion_scheduler() -> IngestionScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = IngestionScheduler()
    return _scheduler
