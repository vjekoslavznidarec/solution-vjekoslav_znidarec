import logging
import time
from collections import defaultdict, deque

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger(__name__)


class InMemoryRateLimiter(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        max_requests: int = 60,
        window_seconds: int = 60,
    ) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: defaultdict[str, deque[float]] = defaultdict(deque)

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        client_key = self._get_client_key(request)
        now = time.monotonic()

        request_times = self.requests[client_key]

        while request_times and now - request_times[0] > self.window_seconds:
            request_times.popleft()

        if len(request_times) >= self.max_requests:
            retry_after = self._calculate_retry_after(
                now=now,
                request_times=request_times,
            )

            logger.warning(
                "Rate limit exceeded for client=%s path=%s",
                client_key,
                request.url.path,
            )

            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded",
                },
                headers={
                    "Retry-After": str(retry_after),
                },
            )

        request_times.append(now)

        response = await call_next(request)

        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, self.max_requests - len(request_times)),
        )

        return response

    def _get_client_key(self, request: Request) -> str:
        if request.client is None:
            return "unknown"

        return request.client.host

    def _calculate_retry_after(
        self,
        now: float,
        request_times: deque[float],
    ) -> int:
        oldest_request = request_times[0]
        retry_after = self.window_seconds - (now - oldest_request)

        return max(1, int(retry_after))
