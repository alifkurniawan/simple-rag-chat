"""
Data model for User.
This is the internal representation of user data in the application.

NOTE: This is NOT a request/response schema.
      Request/response schemas are located in the schema/ folder.
"""
from pydantic import BaseModel, Field


class UserModel(BaseModel):
    """Internal user representation in the application."""
    uid: str = Field(..., description="Firebase UID")
    email: str = Field(..., description="User email")
    display_name: str | None = Field(None, description="User display name")
    photo_url: str | None = Field(None, description="Profile photo URL")
    is_active: bool = Field(True, description="User active status")

