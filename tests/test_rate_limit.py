import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.middleware.rate_limit import InMemoryRateLimiter


@pytest.mark.asyncio
async def test_rate_limiter_blocks_excess_requests() -> None:
    test_app = FastAPI()

    test_app.add_middleware(
        InMemoryRateLimiter,
        max_requests=2,
        window_seconds=60,
    )

    @test_app.get("/ping")
    async def ping() -> dict[str, bool]:
        return {"ok": True}

    async with AsyncClient(
        transport=ASGITransport(app=test_app),
        base_url="http://test",
    ) as client:
        first_response = await client.get("/ping")
        second_response = await client.get("/ping")
        third_response = await client.get("/ping")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert third_response.status_code == 429
    assert third_response.json() == {"detail": "Rate limit exceeded"}
    assert "Retry-After" in third_response.headers
