"""
Dependency injection for Redis client.

Use `get_redis` in routers/services requiring Redis access.

Example usage:
    @router.get("/data")
    async def get_data(redis: RedisClient = Depends(get_redis)):
        cached = await redis.get("key")
"""
from app.core.redis import redis_client, RedisClient


async def get_redis() -> RedisClient:
    """
    Dependency: Return singleton Redis client instance.
    """
    return redis_client

