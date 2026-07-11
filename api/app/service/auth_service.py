"""
Service layer for authentication.

SERVICE LAYER RULES:
- Service MUST NOT import from routers.
- Service MUST NOT return HTTPException. Raise ValueError or custom exceptions.
- Service contains pure business logic only.
- Routers catch exceptions and convert them to HTTP responses.
"""
from app.core.firebase import verify_firebase_token, get_firebase_user
from app.core.security import create_access_token
from app.config.settings import settings


class AuthService:
    """Service to handle authentication logic."""

    def verify_and_create_token(self, firebase_id_token: str) -> dict:
        """
        Login Flow:
        1. Verify Firebase ID token using Firebase Admin SDK.
        2. Fetch user data from Firebase.
        3. Create internal JWT access token.
        4. Return token along with expiry information.

        Args:
            firebase_id_token: Firebase ID Token from client.

        Returns:
            dict containing: access_token, token_type, expires_in

        Raises:
            ValueError: If Firebase token is invalid.
        """
        try:
            # Step 1: Verify Firebase token
            decoded_token = verify_firebase_token(firebase_id_token)
            uid = decoded_token["uid"]
            email = decoded_token.get("email", "")
        except Exception as e:
            raise ValueError(f"Firebase token tidak valid: {str(e)}")

        # Step 2: Create internal JWT
        token_data = {
            "sub": uid,
            "email": email,
        }
        access_token = create_access_token(data=token_data)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    def get_user_from_token(self, token_payload: dict) -> dict:
        """
        Retrieve user information from decoded JWT payload.

        Args:
            token_payload: Decoded JWT payload (from get_current_user dependency).

        Returns:
            dict containing uid and email.
        """
        return {
            "uid": token_payload.get("sub"),
            "email": token_payload.get("email"),
            "is_valid": True,
        }


# Singleton instance
auth_service = AuthService()

