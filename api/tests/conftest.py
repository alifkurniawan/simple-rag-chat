"""
Shared fixtures untuk semua test.

PENTING:
- Semua test HARUS menggunakan fixtures dari file ini untuk mock external services.
- JANGAN pernah konek ke Redis atau Firebase asli saat testing.
- Gunakan `test_client` fixture untuk integration test router.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient


# ============================================================
# FIXTURE: Environment & Settings
# ============================================================
# Set env vars SEBELUM import settings agar tidak error saat load .env

@pytest.fixture(autouse=True)
def mock_env(monkeypatch):
    """
    Auto-use fixture: Set semua env vars yang dibutuhkan settings.
    Ini jalan otomatis di SETIAP test tanpa perlu dipanggil.
    """
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-for-testing-only")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    monkeypatch.setenv("REDIS_HOST", "localhost")
    monkeypatch.setenv("REDIS_PORT", "6379")
    monkeypatch.setenv("REDIS_DB", "0")
    monkeypatch.setenv("REDIS_PASSWORD", "")
    monkeypatch.setenv("FIREBASE_CREDENTIALS_PATH", "./fake-credentials.json")


# ============================================================
# FIXTURE: Mock Redis
# ============================================================

@pytest.fixture
def mock_redis_client():
    """
    Mock Redis client.
    Return AsyncMock yang simulate operasi get/set/delete Redis.

    Contoh penggunaan di test:
        def test_something(mock_redis_client):
            mock_redis_client.get.return_value = '{"key": "value"}'
    """
    mock = AsyncMock()
    mock.get = AsyncMock(return_value=None)
    mock.set = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=True)
    mock.client = mock
    return mock


# ============================================================
# FIXTURE: Mock Firebase
# ============================================================

@pytest.fixture
def mock_firebase_verify():
    """
    Mock fungsi verify_firebase_token.
    Default return decoded token yang valid.

    Contoh penggunaan di test:
        def test_login(mock_firebase_verify):
            mock_firebase_verify.return_value = {"uid": "user123", "email": "test@test.com"}
    """
    with patch("app.core.firebase.verify_firebase_token") as mock:
        mock.return_value = {
            "uid": "test-uid-123",
            "email": "test@example.com",
        }
        yield mock


@pytest.fixture
def mock_firebase_get_user():
    """
    Mock fungsi get_firebase_user.
    Return mock UserRecord object.
    """
    with patch("app.core.firebase.get_firebase_user") as mock:
        user_record = MagicMock()
        user_record.uid = "test-uid-123"
        user_record.email = "test@example.com"
        user_record.display_name = "Test User"
        user_record.photo_url = "https://example.com/photo.jpg"
        user_record.disabled = False
        mock.return_value = user_record
        yield mock


# ============================================================
# FIXTURE: JWT Token
# ============================================================

@pytest.fixture
def valid_jwt_token():
    """
    Generate JWT token yang valid untuk testing.
    Bisa langsung dipakai di header Authorization.
    """
    from app.core.security import create_access_token
    token = create_access_token(data={
        "sub": "test-uid-123",
        "email": "test@example.com",
    })
    return token


@pytest.fixture
def auth_headers(valid_jwt_token):
    """
    Header Authorization yang sudah berisi Bearer token.

    Contoh penggunaan:
        def test_endpoint(test_client, auth_headers):
            response = test_client.get("/users/me", headers=auth_headers)
    """
    return {"Authorization": f"Bearer {valid_jwt_token}"}


# ============================================================
# FIXTURE: FastAPI Test Client
# ============================================================

@pytest.fixture
def test_client(mock_redis_client):
    """
    FastAPI TestClient dengan semua dependency di-mock.
    Gunakan untuk integration test router/endpoint.

    CATATAN: Harus patch Redis dan Firebase SEBELUM import app.
    """
    with patch("app.core.redis.redis_client", mock_redis_client), \
         patch("app.core.firebase.init_firebase", return_value=None), \
         patch("app.core.redis.RedisClient.connect", new_callable=AsyncMock), \
         patch("app.core.redis.RedisClient.disconnect", new_callable=AsyncMock):
        from main import app
        with TestClient(app) as client:
            yield client
