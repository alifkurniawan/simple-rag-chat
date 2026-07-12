"""
Service layer for managing system prompts.

Prompts are stored in Redis scoped by the owner's Firebase UID.
If not set yet, it falls back to the default prompt defined in Settings.

SERVICE LAYER RULES:
- Service MUST NOT import from routers.
- Service MUST NOT return HTTPException. Raise ValueError or custom exceptions.
- Service contains pure business logic.
"""
from app.core.redis import redis_client
from app.config.settings import settings


class PromptService:
    """Service to retrieve and update system prompts owned by specific users."""

    def _get_redis_key(self, uid: str) -> str:
        """Helper to build user-scoped Redis key for system prompt."""
        return f"{settings.PROMPT_REDIS_KEY}:{uid}"

    async def get_prompt(self, uid: str) -> str:
        """
        Retrieve system prompt from Redis for a given user.
        Falls back to default system prompt if not set.

        Args:
            uid: Firebase user UID (owner).

        Returns:
            str: The active system prompt.
        """
        key = self._get_redis_key(uid)
        prompt = await redis_client.get(key)
        if prompt is None:
            return settings.PROMPT_DEFAULT
        return prompt

    async def update_prompt(self, uid: str, new_prompt: str) -> str:
        """
        Update the system prompt in Redis for a given user (persistently, no expiry).

        Args:
            uid: Firebase user UID (owner).
            new_prompt: The new prompt string to save.

        Returns:
            str: Confirmation message.

        Raises:
            ValueError: If prompt is empty.
        """
        if not new_prompt or not new_prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        
        key = self._get_redis_key(uid)
        # Store persistently without expiry
        await redis_client.client.set(key, new_prompt.strip())
        return "Prompt updated successfully."


# Singleton instance
prompt_service = PromptService()
