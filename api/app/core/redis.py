"""
Redis client singleton using async redis-py.
Used for data caching.

Usage pattern:
    await redis_client.connect()        # during startup
    await redis_client.get("key")       # get cache
    await redis_client.set("key", val)  # set cache
    await redis_client.disconnect()     # during shutdown
"""
import redis.asyncio as aioredis
from app.config.settings import settings


class RedisClient:
    def __init__(self):
        self._client: aioredis.Redis | None = None

    async def connect(self):
        """Create connection to Redis server."""
        self._client = aioredis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD or None,
            decode_responses=True,
        )
        # Test connection
        await self._client.ping()

    async def disconnect(self):
        """Close Redis connection."""
        if self._client:
            await self._client.close()

    @property
    def client(self) -> aioredis.Redis:
        """Return redis client instance. Raise error if not connected yet."""
        if self._client is None:
            raise RuntimeError("Redis client is not connected. Call connect() first.")
        return self._client

    async def get(self, key: str) -> str | None:
        return await self.client.get(key)

    async def set(self, key: str, value: str, expire: int = 300):
        """Set cache with default expire of 5 minutes (300 seconds)."""
        await self.client.set(key, value, ex=expire)

    async def delete(self, key: str):
        await self.client.delete(key)


# Singleton instance
redis_client = RedisClient()

