import asyncio
import logging
from contextlib import suppress

from app.db.session import AsyncSessionLocal
from app.services.sync_service import sync_tickets_from_dummyjson

logger = logging.getLogger(__name__)


class BackgroundSyncJob:
    def __init__(self, interval_seconds: int) -> None:
        self.interval_seconds = interval_seconds
        self._task: asyncio.Task | None = None
        self._stop_event = asyncio.Event()

    def start(self) -> None:
        if self._task is not None:
            return

        logger.info(
            "Starting background sync job with interval=%s seconds",
            self.interval_seconds,
        )
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        if self._task is None:
            return

        logger.info("Stopping background sync job")
        self._stop_event.set()
        self._task.cancel()

        with suppress(asyncio.CancelledError):
            await self._task

        self._task = None

    async def _run(self) -> None:
        while not self._stop_event.is_set():
            try:
                await self._sync_once()
            except Exception:
                logger.exception("Background sync failed")

            try:
                await asyncio.wait_for(
                    self._stop_event.wait(),
                    timeout=self.interval_seconds,
                )
            except TimeoutError:
                continue

    async def _sync_once(self) -> None:
        logger.info("Background sync started")

        async with AsyncSessionLocal() as db:
            result = await sync_tickets_from_dummyjson(db=db)

        logger.info("Background sync finished: %s", result)
