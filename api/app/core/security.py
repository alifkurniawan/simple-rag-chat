"""
JWT utility functions.
Used to create and validate INTERNAL application JWT access tokens.

Flow:
1. Client logins with Firebase ID Token.
2. Server verifies Firebase token -> valid -> server issues internal JWT.
3. Client uses internal JWT to access endpoints requiring authentication.
"""
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from app.config.settings import settings


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create JWT access token.

    Args:
        data: Payload to encode into JWT. Must contain "sub" (subject/user id).
        expires_delta: Token validity duration. Defaults from settings.

    Returns:
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """
    Decode and verify JWT access token.

    Args:
        token: JWT token string.

    Returns:
        dict: Decoded payload.

    Raises:
        JWTError: If token is invalid or expired.
    """
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )
    return payload

