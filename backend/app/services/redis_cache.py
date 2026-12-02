"""Redis client for caching and rate limiting."""

import json
import os
import time
from typing import Any, Optional

import redis.asyncio as aioredis
from app.core.config import get_settings

_redis: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    """Get Redis connection (singleton)."""
    global _redis
    if _redis is None:
        settings = get_settings()
        # Используем os.getenv напрямую — model_extra не работает в Pydantic v2
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        _redis = aioredis.from_url(
            redis_url,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
            health_check_interval=30,
        )
    return _redis


async def close_redis() -> None:
    """Close Redis connection."""
    global _redis
    if _redis:
        await _redis.close()


async def redis_cache_get(key: str) -> Optional[Any]:
    """Get value from Redis cache."""
    try:
        r = await get_redis()
        data = await r.get(key)
        if data:
            return json.loads(data)
    except Exception:
        pass
    return None


async def redis_cache_set(key: str, value: Any, ttl: int = 300) -> bool:
    """Set value in Redis cache with TTL (default 5 min)."""
    try:
        r = await get_redis()
        await r.setex(key, ttl, json.dumps(value, default=str))
        return True
    except Exception:
        return False


async def redis_cache_delete(key: str) -> bool:
    """Delete key from Redis cache."""
    try:
        r = await get_redis()
        await r.delete(key)
        return True
    except Exception:
        return False


async def is_redis_available() -> bool:
    """Check if Redis is available."""
    try:
        r = await get_redis()
        return await r.ping()
    except Exception:
        return False
