"""
Integration test untuk app/router/auth.py

Test endpoint:
- POST /auth/login: login dengan Firebase token
- GET  /auth/verify-token: verify JWT token

CATATAN:
- Test ini menggunakan FastAPI TestClient.
- Semua external service (Firebase, Redis) di-mock.
"""
from unittest.mock import patch, MagicMock, AsyncMock
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """
    TestClient dengan Firebase dan Redis di-mock.
    Setiap test mendapat client baru (isolasi).
    """
    with patch("app.core.firebase.init_firebase", return_value=None), \
         patch("app.core.redis.RedisClient.connect", new_callable=AsyncMock), \
         patch("app.core.redis.RedisClient.disconnect", new_callable=AsyncMock):
        from main import app
        with TestClient(app) as c:
            yield c


class TestLoginEndpoint:
    """Test POST /auth/login."""

    @patch("app.service.auth_service.verify_firebase_token")
    def test_login_success(self, mock_verify, client):
        """Login berhasil harus return 200 dengan access_token."""
        mock_verify.return_value = {
            "uid": "user-123",
            "email": "test@example.com",
        }

        response = client.post("/auth/login", json={
            "firebase_id_token": "valid-firebase-token",
        })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

    @patch("app.service.auth_service.verify_firebase_token")
    def test_login_invalid_token(self, mock_verify, client):
        """Firebase token invalid harus return 401."""
        mock_verify.side_effect = Exception("Invalid token")

        response = client.post("/auth/login", json={
            "firebase_id_token": "invalid-token",
        })

        assert response.status_code == 401

    def test_login_missing_body(self, client):
        """Request tanpa body harus return 422 (validation error)."""
        response = client.post("/auth/login")

        assert response.status_code == 422

    def test_login_empty_token(self, client):
        """Token kosong di body harus tetap diproses (Firebase yang reject)."""
        with patch("app.service.auth_service.verify_firebase_token") as mock_verify:
            mock_verify.side_effect = Exception("Empty token")

            response = client.post("/auth/login", json={
                "firebase_id_token": "",
            })

            # Bisa 401 karena Firebase reject empty token
            assert response.status_code == 401


class TestVerifyTokenEndpoint:
    """Test GET /auth/verify-token."""

    def test_verify_valid_token(self, client, valid_jwt_token):
        """JWT token valid harus return 200 dengan info user."""
        response = client.get(
            "/auth/verify-token",
            headers={"Authorization": f"Bearer {valid_jwt_token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["uid"] == "test-uid-123"
        assert data["email"] == "test@example.com"
        assert data["is_valid"] is True

    def test_verify_without_token(self, client):
        """Request tanpa token harus return 403."""
        response = client.get("/auth/verify-token")

        assert response.status_code == 403

    def test_verify_invalid_token(self, client):
        """Token invalid harus return 401."""
        response = client.get(
            "/auth/verify-token",
            headers={"Authorization": "Bearer invalid-token-here"},
        )

        assert response.status_code == 401
