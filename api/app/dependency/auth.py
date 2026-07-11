"""
Dependency injection for authentication.

Use `get_current_user` as dependency in routers requiring auth.

Example usage in router:
    @router.get("/me")
    async def get_me(current_user: dict = Depends(get_current_user)):
        return current_user
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError
from app.core.security import decode_access_token

# HTTPBearer automatically extracts the token from "Authorization: Bearer <token>" header
security_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
) -> dict:
    """
    Dependency: Extract and validate JWT token from request header.

    Returns:
        dict: JWT payload containing user info (uid, email, etc).

    Raises:
        HTTPException 401: If the token is invalid or expired.
    """
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
        uid: str = payload.get("sub")
        if uid is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token does not contain user ID.",
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired.",
        )

