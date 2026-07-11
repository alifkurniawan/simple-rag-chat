"""
Router for authentication endpoints.

All auth endpoints are nested under the /auth prefix (registered in main.py).

Endpoints:
    POST /auth/login            - Log in using Firebase ID Token, returns internal JWT.
    GET  /auth/verify-token     - Verify internal JWT token, returns user info.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schema.auth import FirebaseLoginRequest, TokenResponse, VerifyTokenResponse
from app.service.auth_service import auth_service
from app.dependency.auth import get_current_user

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(request: FirebaseLoginRequest):
    """
    Log in using Firebase ID Token.

    Flow:
    1. Client authenticates with Firebase Auth (Google Sign-In, email/password, etc).
    2. Client sends Firebase ID Token to this endpoint.
    3. Server verifies token via Firebase Admin SDK.
    4. Server issues internal JWT access token.
    5. Client uses internal JWT to access other endpoints.
    """
    try:
        result = auth_service.verify_and_create_token(request.firebase_id_token)
        return TokenResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


@router.get("/verify-token", response_model=VerifyTokenResponse)
async def verify_token(current_user: dict = Depends(get_current_user)):
    """
    Verify if JWT token is still valid.
    This endpoint requires the JWT token in the Authorization header.

    Useful for clients to check if their token has expired.
    """
    result = auth_service.get_user_from_token(current_user)
    return VerifyTokenResponse(**result)

