import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.stats import router as stats_router
from app.api.routes.sync import router as sync_router
from app.api.routes.tickets import router as tickets_router
from app.core.logging_config import setup_logging
from app.core.settings import settings
from app.middleware.rate_limit import InMemoryRateLimiter
from app.services.background_sync import BackgroundSyncJob

setup_logging()

logger = logging.getLogger(__name__)

background_sync_job = BackgroundSyncJob(
    interval_seconds=settings.background_sync_interval_seconds,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.background_sync_enabled:
        background_sync_job.start()

    yield

    if settings.background_sync_enabled:
        await background_sync_job.stop()


app = FastAPI(
    title="TicketHub",
    description="REST service for support tickets",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    InMemoryRateLimiter,
    max_requests=60,
    window_seconds=60,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Unhandled error while processing %s %s",
            request.method,
            request.url.path,
        )
        raise

    process_time = (time.perf_counter() - start_time) * 1000

    logger.info(
        "%s %s completed with status %s in %.2f ms",
        request.method,
        request.url.path,
        response.status_code,
        process_time,
    )

    return response


app.include_router(auth_router)
app.include_router(health_router)
app.include_router(tickets_router)
app.include_router(sync_router)
app.include_router(stats_router)


@app.get("/")
async def root():
    return {"message": "TicketHub API is running"}
