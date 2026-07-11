"""
Service layer for caching using Redis.
All cache interactions MUST go through this service, DO NOT use redis_client directly.

Usage pattern:
    data = await cache_service.get_or_set(
        key="user:123",
        fallback=lambda: fetch_user_from_db("123"),
        expire=600,
    )
"""
import json
from app.core.redis import redis_client


class CacheService:
    """Wrapper service for Redis caching operations."""

    async def get(self, key: str) -> dict | list | str | None:
        """
        Get value from cache.
        Automatically parses JSON if the value is a JSON string.

        Args:
            key: Cache key.

        Returns:
            Parsed value or None if cache miss.
        """
        value = await redis_client.get(key)
        if value is None:
            return None
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value

    async def set(self, key: str, value, expire: int = 300):
        """
        Set value to cache.
        Automatically serializes to JSON if value is dict/list.

        Args:
            key: Cache key.
            value: Value to store.
            expire: Expire time in seconds (default 5 minutes).
        """
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await redis_client.set(key, value, expire=expire)

    async def delete(self, key: str):
        """Delete cache by key."""
        await redis_client.delete(key)

    async def get_or_set(self, key: str, fallback, expire: int = 300):
        """
        Get from cache. If not present, execute fallback and save the result.

        Args:
            key: Cache key.
            fallback: Callable (can be async) returning data if cache miss.
            expire: Expire time in seconds.

        Returns:
            Data from cache or fallback.
        """
        cached = await self.get(key)
        if cached is not None:
            return cached

        # Cache miss - execute fallback
        import asyncio
        if asyncio.iscoroutinefunction(fallback):
            data = await fallback()
        else:
            data = fallback()

        await self.set(key, data, expire=expire)
        return data


# Singleton instance
cache_service = CacheService()

