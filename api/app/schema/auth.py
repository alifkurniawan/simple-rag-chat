"""
Schemas for authentication endpoint requests and responses.

Use these schemas in routers for input validation and output formatting.
DO NOT return dictionaries directly in routers, always use schemas.
"""
from pydantic import BaseModel, Field


class FirebaseLoginRequest(BaseModel):
    """Request body for logging in using a Firebase ID Token."""
    firebase_id_token: str = Field(
        ...,
        description="Firebase ID Token retrieved from Firebase Auth on the client.",
        examples=["eyJhbGciOiJSUzI1NiIs..."],
    )


class TokenResponse(BaseModel):
    """Response after successful login. Contains the internal JWT access token."""
    access_token: str = Field(..., description="Internal JWT access token")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")
    expires_in: int = Field(..., description="Token validity duration in seconds")


class VerifyTokenResponse(BaseModel):
    """Token verification response. Returns user info from the token."""
    uid: str
    email: str
    is_valid: bool = True

