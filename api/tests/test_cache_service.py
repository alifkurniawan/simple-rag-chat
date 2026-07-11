"""
Unit test untuk app/service/cache_service.py

Test cases:
- get: return parsed JSON dari cache
- get: return None jika cache miss
- set: serialize dict ke JSON sebelum simpan
- delete: hapus cache key
- get_or_set: return cache hit tanpa panggil fallback
- get_or_set: panggil fallback saat cache miss dan simpan hasilnya
"""
import json
from unittest.mock import AsyncMock, patch
import pytest
from app.service.cache_service import CacheService


@pytest.fixture
def cache_svc():
    """Buat instance CacheService baru."""
    return CacheService()


@pytest.fixture
def mock_redis():
    """Mock redis_client yang dipakai CacheService."""
    with patch("app.service.cache_service.redis_client") as mock:
        mock.get = AsyncMock(return_value=None)
        mock.set = AsyncMock()
        mock.delete = AsyncMock()
        yield mock


class TestCacheGet:
    """Test operasi get cache."""

    @pytest.mark.asyncio
    async def test_get_returns_none_on_miss(self, cache_svc, mock_redis):
        """Cache miss harus return None."""
        mock_redis.get.return_value = None

        result = await cache_svc.get("nonexistent-key")

        assert result is None

    @pytest.mark.asyncio
    async def test_get_parses_json_string(self, cache_svc, mock_redis):
        """Value JSON di cache harus di-parse ke dict."""
        mock_redis.get.return_value = '{"name": "John", "age": 30}'

        result = await cache_svc.get("user:123")

        assert result == {"name": "John", "age": 30}

    @pytest.mark.asyncio
    async def test_get_returns_plain_string(self, cache_svc, mock_redis):
        """Value non-JSON di cache harus return as-is."""
        mock_redis.get.return_value = "plain-string-value"

        result = await cache_svc.get("key")

        assert result == "plain-string-value"


class TestCacheSet:
    """Test operasi set cache."""

    @pytest.mark.asyncio
    async def test_set_serializes_dict_to_json(self, cache_svc, mock_redis):
        """Dict harus di-serialize ke JSON sebelum disimpan."""
        data = {"name": "John"}

        await cache_svc.set("key", data, expire=600)

        mock_redis.set.assert_called_once_with("key", json.dumps(data), expire=600)

    @pytest.mark.asyncio
    async def test_set_stores_string_directly(self, cache_svc, mock_redis):
        """String biasa langsung disimpan tanpa serialize."""
        await cache_svc.set("key", "plain-value", expire=300)

        mock_redis.set.assert_called_once_with("key", "plain-value", expire=300)


class TestCacheDelete:
    """Test operasi delete cache."""

    @pytest.mark.asyncio
    async def test_delete_calls_redis_delete(self, cache_svc, mock_redis):
        """Delete harus memanggil redis.delete dengan key yang benar."""
        await cache_svc.delete("user:123")

        mock_redis.delete.assert_called_once_with("user:123")


class TestCacheGetOrSet:
    """Test pattern get_or_set (cache-aside)."""

    @pytest.mark.asyncio
    async def test_returns_cached_value_without_calling_fallback(self, cache_svc, mock_redis):
        """Jika cache hit, return value dari cache dan JANGAN panggil fallback."""
        mock_redis.get.return_value = '{"cached": true}'
        fallback = AsyncMock(return_value={"cached": False})

        result = await cache_svc.get_or_set("key", fallback, expire=300)

        assert result == {"cached": True}
        fallback.assert_not_called()

    @pytest.mark.asyncio
    async def test_calls_fallback_on_cache_miss(self, cache_svc, mock_redis):
        """Jika cache miss, panggil fallback dan simpan hasilnya."""
        mock_redis.get.return_value = None
        fallback_data = {"fetched": True}
        fallback = AsyncMock(return_value=fallback_data)

        result = await cache_svc.get_or_set("key", fallback, expire=600)

        assert result == fallback_data
        fallback.assert_called_once()
        mock_redis.set.assert_called_once()

    @pytest.mark.asyncio
    async def test_works_with_sync_fallback(self, cache_svc, mock_redis):
        """Fallback sync (bukan async) juga harus bisa dipakai."""
        mock_redis.get.return_value = None

        def sync_fallback():
            return {"sync": True}

        result = await cache_svc.get_or_set("key", sync_fallback, expire=300)

        assert result == {"sync": True}
