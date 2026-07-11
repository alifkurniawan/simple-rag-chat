"""
Dependency injection for Firebase operations.

Provides verify token function as a dependency
to make it easy to mock during testing.
"""
from app.core.firebase import verify_firebase_token


async def get_firebase_verifier():
    """
    Dependency: Return verify_firebase_token function.
    This facilitates unit testing since it can be overridden.
    """
    return verify_firebase_token

