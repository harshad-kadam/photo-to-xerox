from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Optional

from redis.asyncio import Redis

from app.core.exceptions import RateLimitError
from app.core.logging import get_logger

logger = get_logger(__name__)


class SlidingWindowRateLimiter:
    """Sliding-window rate limiter supporting Redis with safe in-memory fallback."""

    def __init__(
        self,
        *,
        enabled: bool,
        max_requests: int,
        window_seconds: int,
        redis_url: str = "",
    ) -> None:
        self.enabled = enabled
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._redis_url = redis_url.strip()
        self._redis: Optional[Redis] = None
        self._memory_buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        """Connect to Redis if configured."""
        if not self._redis_url:
            return
        try:
            client = Redis.from_url(self._redis_url, decode_responses=True, socket_timeout=2.0)
            await client.ping()
            self._redis = client
            logger.info("Connected to Redis for rate limiting")
        except Exception as exc:
            logger.warning(
                "Redis unavailable; using in-memory rate limiting",
                extra={"extra_data": {"reason": str(exc)}},
            )
            self._redis = None

    async def close(self) -> None:
        """Close Redis connection on shutdown."""
        if self._redis is not None:
            await self._redis.aclose()
            self._redis = None

    async def health_status(self) -> str:
        """Return Redis backend status for /health endpoint."""
        if not self._redis_url:
            return "in_memory"
        if self._redis is None:
            return "degraded_in_memory"
        try:
            await self._redis.ping()
            return "redis_ok"
        except Exception:
            return "degraded_in_memory"

    async def check(self, client_key: str) -> None:
        """Verify client has not exceeded the sliding-window limit."""
        if not self.enabled:
            return

        if self._redis is not None:
            try:
                await self._check_redis(client_key)
                return
            except RateLimitError:
                raise
            except Exception as exc:
                logger.warning(
                    "Redis rate limit check failed; falling back to memory",
                    extra={"extra_data": {"reason": str(exc)}},
                )

        await self._check_memory(client_key)

    async def _check_redis(self, client_key: str) -> None:
        assert self._redis is not None
        now = time.time()
        window_start = now - self.window_seconds
        key = f"rl:{client_key}"

        pipe = self._redis.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zcard(key)
        pipe.zadd(key, {f"{now}": now})
        pipe.expire(key, self.window_seconds)
        results = await pipe.execute()

        current_count = int(results[1])
        if current_count >= self.max_requests:
            raise RateLimitError(retry_after=self.window_seconds)

    async def _check_memory(self, client_key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        async with self._lock:
            bucket = self._memory_buckets[client_key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
                raise RateLimitError(retry_after=retry_after)
            bucket.append(now)
