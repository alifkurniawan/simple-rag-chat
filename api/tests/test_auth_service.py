"""
Unit test untuk app/service/auth_service.py

Test cases:
- verify_and_create_token: happy path (Firebase token valid)
- verify_and_create_token: Firebase token invalid harus raise ValueError
- get_user_from_token: extract user info dari JWT payload
"""
from unittest.mock import patch
import pytest
from app.service.auth_service import AuthService


class TestVerifyAndCreateToken:
    """Test flow login: verify Firebase token -> create JWT."""

    def setup_method(self):
        """Buat instance AuthService baru untuk setiap test."""
        self.service = AuthService()

    @patch("app.service.auth_service.verify_firebase_token")
    def test_success_returns_access_token(self, mock_verify):
        """Login berhasil harus return access_token, token_type, expires_in."""
        mock_verify.return_value = {
            "uid": "user-abc",
            "email": "user@example.com",
        }

        result = self.service.verify_and_create_token("valid-firebase-token")

        assert "access_token" in result
        assert result["token_type"] == "bearer"
        assert result["expires_in"] > 0
        assert isinstance(result["access_token"], str)

    @patch("app.service.auth_service.verify_firebase_token")
    def test_success_calls_verify_with_correct_token(self, mock_verify):
        """Service harus memanggil verify_firebase_token dengan token yang benar."""
        mock_verify.return_value = {"uid": "user-abc", "email": "a@b.com"}

        self.service.verify_and_create_token("my-firebase-token")

        mock_verify.assert_called_once_with("my-firebase-token")

    @patch("app.service.auth_service.verify_firebase_token")
    def test_invalid_token_raises_value_error(self, mock_verify):
        """Firebase token invalid harus raise ValueError."""
        mock_verify.side_effect = Exception("Token invalid")

        with pytest.raises(ValueError, match="Firebase token tidak valid"):
            self.service.verify_and_create_token("invalid-token")


class TestGetUserFromToken:
    """Test extract user info dari decoded JWT payload."""

    def setup_method(self):
        self.service = AuthService()

    def test_returns_user_info(self):
        """Harus return uid, email, dan is_valid dari payload."""
        payload = {"sub": "user-abc", "email": "user@test.com", "exp": 9999999}

        result = self.service.get_user_from_token(payload)

        assert result["uid"] == "user-abc"
        assert result["email"] == "user@test.com"
        assert result["is_valid"] is True

    def test_handles_missing_email(self):
        """Jika email tidak ada di payload, return None untuk email."""
        payload = {"sub": "user-abc"}

        result = self.service.get_user_from_token(payload)

        assert result["uid"] == "user-abc"
        assert result["email"] is None
