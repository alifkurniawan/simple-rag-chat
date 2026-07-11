"""
Unit test untuk app/core/security.py

Test cases:
- create_access_token: buat token dengan payload yang benar
- decode_access_token: decode token dan validasi payload
- expired token: token yang sudah expired harus raise error
- invalid token: token random harus raise error
"""
from datetime import timedelta
from jose import JWTError
import pytest
from app.core.security import create_access_token, decode_access_token


class TestCreateAccessToken:
    """Test pembuatan JWT token."""

    def test_create_token_returns_string(self):
        """Token yang dibuat harus berupa string."""
        token = create_access_token(data={"sub": "user123"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_token_with_custom_expiry(self):
        """Token bisa dibuat dengan custom expiry."""
        token = create_access_token(
            data={"sub": "user123"},
            expires_delta=timedelta(minutes=30),
        )
        payload = decode_access_token(token)
        assert payload["sub"] == "user123"

    def test_token_contains_payload_data(self):
        """Token harus mengandung semua data yang dikirim."""
        data = {"sub": "user123", "email": "test@example.com"}
        token = create_access_token(data=data)
        payload = decode_access_token(token)
        assert payload["sub"] == "user123"
        assert payload["email"] == "test@example.com"

    def test_token_contains_exp_claim(self):
        """Token harus mengandung claim 'exp' (expiration)."""
        token = create_access_token(data={"sub": "user123"})
        payload = decode_access_token(token)
        assert "exp" in payload


class TestDecodeAccessToken:
    """Test decode/verify JWT token."""

    def test_decode_valid_token(self):
        """Token yang valid harus bisa di-decode."""
        token = create_access_token(data={"sub": "user123", "email": "a@b.com"})
        payload = decode_access_token(token)
        assert payload["sub"] == "user123"
        assert payload["email"] == "a@b.com"

    def test_decode_expired_token(self):
        """Token yang sudah expired harus raise JWTError."""
        token = create_access_token(
            data={"sub": "user123"},
            expires_delta=timedelta(seconds=-1),  # sudah expired
        )
        with pytest.raises(JWTError):
            decode_access_token(token)

    def test_decode_invalid_token(self):
        """Token random/invalid harus raise JWTError."""
        with pytest.raises(JWTError):
            decode_access_token("this-is-not-a-valid-token")

    def test_decode_tampered_token(self):
        """Token yang diubah/tamper harus raise JWTError."""
        token = create_access_token(data={"sub": "user123"})
        tampered = token[:-5] + "XXXXX"  # ubah 5 karakter terakhir
        with pytest.raises(JWTError):
            decode_access_token(tampered)
