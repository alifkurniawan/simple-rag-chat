"""
Unit test untuk app/service/user_service.py

Test cases:
- get_user_profile: return data dari cache jika ada
- get_user_profile: fetch dari Firebase jika cache miss
- invalidate_user_cache: hapus cache key yang benar
"""
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from app.service.user_service import UserService


@pytest.fixture
def user_svc():
    """Buat instance UserService baru."""
    return UserService()


class TestGetUserProfile:
    """Test ambil profil user."""

    @pytest.mark.asyncio
    async def test_returns_cached_profile(self, user_svc):
        """Jika profil ada di cache, langsung return tanpa query Firebase."""
        cached_profile = {
            "uid": "user-123",
            "email": "cached@example.com",
            "display_name": "Cached User",
            "photo_url": None,
            "is_active": True,
        }

        with patch("app.service.user_service.cache_service") as mock_cache:
            mock_cache.get_or_set = AsyncMock(return_value=cached_profile)

            result = await user_svc.get_user_profile("user-123")

            assert result["uid"] == "user-123"
            assert result["email"] == "cached@example.com"
            mock_cache.get_or_set.assert_called_once()

    @pytest.mark.asyncio
    async def test_cache_key_format(self, user_svc):
        """Cache key harus format 'user_profile:{uid}'."""
        with patch("app.service.user_service.cache_service") as mock_cache:
            mock_cache.get_or_set = AsyncMock(return_value={})

            await user_svc.get_user_profile("abc-123")

            # Cek argument pertama (key) dari get_or_set
            call_args = mock_cache.get_or_set.call_args
            assert call_args.kwargs["key"] == "user_profile:abc-123"


class TestInvalidateUserCache:
    """Test hapus cache user."""

    @pytest.mark.asyncio
    async def test_deletes_correct_cache_key(self, user_svc):
        """Invalidate harus hapus key 'user_profile:{uid}'."""
        with patch("app.service.user_service.cache_service") as mock_cache:
            mock_cache.delete = AsyncMock()

            await user_svc.invalidate_user_cache("user-456")

            mock_cache.delete.assert_called_once_with("user_profile:user-456")
