"""
Service layer for user operations.

This service depends on:
- cache_service: for caching user data
- Firebase Admin: to fetch user data from Firebase
"""
from app.core.firebase import get_firebase_user
from app.service.cache_service import cache_service


class UserService:
    """Service for user-related operations."""

    async def get_user_profile(self, uid: str) -> dict:
        """
        Retrieve user profile. Checks cache first, falls back to Firebase on cache miss.

        Args:
            uid: Firebase user UID.

        Returns:
            dict containing user profile.
        """
        cache_key = f"user_profile:{uid}"

        async def fetch_from_firebase():
            user_record = get_firebase_user(uid)
            return {
                "uid": user_record.uid,
                "email": user_record.email,
                "display_name": user_record.display_name,
                "photo_url": user_record.photo_url,
                "is_active": not user_record.disabled,
            }

        return await cache_service.get_or_set(
            key=cache_key,
            fallback=fetch_from_firebase,
            expire=600,  # Cache for 10 minutes
        )

    async def invalidate_user_cache(self, uid: str):
        """
        Invalidate user cache. Call this after profile updates.

        Args:
            uid: Firebase user UID.
        """
        cache_key = f"user_profile:{uid}"
        await cache_service.delete(cache_key)


# Singleton instance
user_service = UserService()

