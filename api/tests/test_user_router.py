"""
Integration test untuk app/router/user.py

Test endpoint:
- GET /users/me: ambil profil user yang sedang login

CATATAN:
- Semua endpoint di user router MEMBUTUHKAN authentication.
- Test harus selalu kirim JWT token di header.
"""
from unittest.mock import patch, AsyncMock
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """TestClient dengan mock dependencies."""
    with patch("app.core.firebase.init_firebase", return_value=None), \
         patch("app.core.redis.RedisClient.connect", new_callable=AsyncMock), \
         patch("app.core.redis.RedisClient.disconnect", new_callable=AsyncMock):
        from main import app
        with TestClient(app) as c:
            yield c


class TestGetMyProfile:
    """Test GET /users/me."""

    @patch("app.service.user_service.cache_service")
    @patch("app.service.user_service.get_firebase_user")
    def test_get_profile_success(self, mock_fb_user, mock_cache, client, valid_jwt_token):
        """Request dengan token valid harus return profil user."""
        profile_data = {
            "uid": "test-uid-123",
            "email": "test@example.com",
            "display_name": "Test User",
            "photo_url": "https://example.com/photo.jpg",
            "is_active": True,
        }
        mock_cache.get_or_set = AsyncMock(return_value=profile_data)

        response = client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {valid_jwt_token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["uid"] == "test-uid-123"
        assert data["email"] == "test@example.com"
        assert data["display_name"] == "Test User"

    def test_get_profile_without_auth(self, client):
        """Request tanpa token harus return 403."""
        response = client.get("/users/me")

        assert response.status_code == 403

    def test_get_profile_invalid_token(self, client):
        """Request dengan token invalid harus return 401."""
        response = client.get(
            "/users/me",
            headers={"Authorization": "Bearer invalid-token"},
        )

        assert response.status_code == 401
