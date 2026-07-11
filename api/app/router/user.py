"""
Router for user endpoints.

All user endpoints are nested under the /users prefix (registered in main.py).
All endpoints here REQUIRE authentication (JWT token).

Endpoints:
    GET  /users/me       - Get currently logged-in user profile.
"""
from fastapi import APIRouter, Depends
from app.schema.user import UserProfileResponse
from app.service.user_service import user_service
from app.dependency.auth import get_current_user

router = APIRouter()


@router.get("/me", response_model=UserProfileResponse)
async def get_my_profile(current_user: dict = Depends(get_current_user)):
    """
    Get profile of the currently logged-in user.
    Data is cached in Redis for 10 minutes.
    """
    uid = current_user["sub"]
    profile = await user_service.get_user_profile(uid)
    return UserProfileResponse(**profile)

