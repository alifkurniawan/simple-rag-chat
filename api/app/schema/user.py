"""
Schemas for user endpoint requests and responses.
"""
from pydantic import BaseModel, Field


class UserProfileResponse(BaseModel):
    """Response schema for user profile."""
    uid: str
    email: str
    display_name: str | None = None
    photo_url: str | None = None
    is_active: bool = True


class UpdateProfileRequest(BaseModel):
    """Request body to update user profile."""
    display_name: str | None = Field(None, description="New display name")
    photo_url: str | None = Field(None, description="New profile photo URL")

