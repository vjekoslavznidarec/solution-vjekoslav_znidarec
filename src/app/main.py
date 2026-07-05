from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.stats import router as stats_router
from app.api.routes.sync import router as sync_router
from app.api.routes.tickets import router as tickets_router

app = FastAPI(
    title="TicketHub",
    description="REST service for support tickets",
    version="0.1.0",
)

app.include_router(tickets_router)
app.include_router(sync_router)
app.include_router(health_router)
app.include_router(stats_router)


@app.get("/")
async def root():
    return {"message": "TicketHub API is running"}
