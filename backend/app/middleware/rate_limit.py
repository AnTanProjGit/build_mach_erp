"""Rate limiting middleware — Redis-backed for multi-worker deployment."""

import time
from typing import List, Optional

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.services.redis_cache import get_redis


# Default: 100 requests per 60 seconds per IP
DEFAULT_RATE_LIMIT = 100
DEFAULT_RATE_WINDOW = 60

# Auth endpoints — strict limit for brute-force protection
AUTH_RATE_LIMIT = 10
AUTH_RATE_WINDOW = 60

# Auth endpoint patterns
AUTH_PATHS = [
    "/api/v1/auth/login",
    "/api/v1/auth/bootstrap-password",
    "/api/v1/auth/register",
]


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Redis-backed rate limiter with per-endpoint limits."""

    def __init__(
        self,
        app,
        rate_limit: int = DEFAULT_RATE_LIMIT,
        rate_window: int = DEFAULT_RATE_WINDOW,
        excluded_paths: Optional[List[str]] = None,
    ):
        super().__init__(app)
        self.rate_limit = rate_limit
        self.rate_window = rate_window
        self.excluded_paths = excluded_paths or ["/api/v1/health", "/docs", "/openapi.json"]

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request, considering proxies."""
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host or "unknown"

    def _is_auth_path(self, path: str) -> bool:
        """Check if path is an auth endpoint."""
        return any(path.startswith(auth_path) for auth_path in AUTH_PATHS)

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path

        # Skip excluded paths
        if any(path.startswith(excluded) for excluded in self.excluded_paths):
            return await call_next(request)

        ip = self._get_client_ip(request)
        now = time.time()

        # Determine rate limit based on endpoint type
        if self._is_auth_path(path):
            rate_limit = AUTH_RATE_LIMIT
            window = AUTH_RATE_WINDOW
        else:
            rate_limit = self.rate_limit
            window = self.rate_window

        # Use Redis for distributed rate limiting
        try:
            r = await get_redis()
            key = f"ratelimit:{ip}:{path}"
            
            # Use sliding window with Redis sorted sets
            window_start = now - window
            
            # Remove old entries
            await r.zremrangebyscore(key, 0, window_start)
            
            # Count current requests
            current_count = await r.zcard(key)
            
            if current_count >= rate_limit:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Превышен лимит запросов. Повторите через несколько секунд.",
                        "retryAfter": window,
                    },
                    headers={"Retry-After": str(window)},
                )
            
            # Add current request
            await r.zadd(key, {f"{now}:{id(request)}": now})
            await r.expire(key, window)
            
        except Exception:
            # If Redis is down, allow request (fail open)
            # Log warning but don't block
            pass

        response = await call_next(request)
        return response
