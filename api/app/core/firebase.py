"""
Initialize Firebase Admin SDK.
Should only be initialized ONCE during app startup.

Firebase Admin is used for:
    - Verifying Firebase ID Token sent by clients
    - Fetching user information from Firebase Auth
"""
import firebase_admin
from firebase_admin import credentials, auth as firebase_auth
from app.config.settings import settings


def init_firebase():
    """
    Initialize Firebase Admin SDK with service account credentials.
    Call this function in lifespan startup.
    Do not call more than once.
    """
    if not firebase_admin._apps:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)


def verify_firebase_token(id_token: str) -> dict:
    """
    Verify Firebase ID Token.

    Args:
        id_token: Firebase ID token from client (string).

    Returns:
        dict: Decoded token containing uid, email, etc.

    Raises:
        firebase_admin.auth.InvalidIdTokenError: If token is invalid.
        firebase_admin.auth.ExpiredIdTokenError: If token is expired.
    """
    decoded_token = firebase_auth.verify_id_token(id_token)
    return decoded_token


def get_firebase_user(uid: str) -> firebase_auth.UserRecord:
    """
    Get user data from Firebase Auth by UID.

    Args:
        uid: Firebase user UID.

    Returns:
        UserRecord object from Firebase.
    """
    return firebase_auth.get_user(uid)

