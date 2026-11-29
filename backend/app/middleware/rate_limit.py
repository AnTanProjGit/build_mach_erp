"""Rate limiting middleware — prevents API abuse."""

import time
from collections import defaultdict
from typing import Dict, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

# Default: 100 requests per 60 seconds per IP
DEFAULT_RATE_LIMIT = 100
DEFAULT_RATE_WINDOW = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory rate limiter (per-IP)."""

    def __init__(
        self,
        app,
        rate_limit: int = DEFAULT_RATE_LIMIT,
        rate_window: int = DEFAULT_RATE_WINDOW,
        excluded_paths: list = None,
    ):
        super().__init__(app)
        self.rate_limit = rate_limit
        self.rate_window = rate_window
        self.excluded_paths = excluded_paths or ["/api/v1/health", "/docs", "/openapi.json"]
        # Store: {ip: [(timestamp, response_status), ...]}
        self._requests: Dict[str, list] = defaultdict(list)

    def _cleanup(self, ip: str, now: float) -> None:
        """Remove expired entries for an IP."""
        cutoff = now - self.rate_window
        self._requests[ip] = [
            (ts, status) for ts, status in self._requests[ip] if ts > cutoff
        ]

    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip excluded paths
        if any(request.url.path.startswith(path) for path in self.excluded_paths):
            return await call_next(request)

        ip = self._get_client_ip(request)
        now = time.time()

        self._cleanup(ip, now)

        if len(self._requests[ip]) >= self.rate_limit:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Превышен лимит запросов. Повторите через несколько секунд.",
                    "retryAfter": self.rate_window,
                },
                headers={"Retry-After": str(self.rate_window)},
            )

        self._requests[ip].append((now, 0))

        response = await call_next(request)
        # Track the response status
        if ip in self._requests:
            self._requests[ip][-1] = (now, response.status_code)

        return response

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request, considering proxies."""
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host or "unknown"
