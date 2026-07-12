"""
Load environment variables using pydantic-settings.
All configurations must be defined in this class, DO NOT hardcode values in other files.
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # App
    APP_NAME: str = "simple-chat-rag-api"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    CORS_ALLOW_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # JWT
    JWT_SECRET_KEY: str = Field(..., description="Secret key for signing JWT")
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""

    # Firebase
    FIREBASE_CREDENTIALS_PATH: str = "./firebase-service-account.json"

    # LLM
    LLM_PROVIDER: str = "google"
    GOOGLE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    LLM_MODEL_NAME: str = "gemini-2.5-flash"

    # ChromaDB
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001
    CHROMA_COLLECTION_NAME: str = "rag_documents"

    # Embedding
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    # Prompt Storage
    PROMPT_REDIS_KEY: str = "system_prompt"
    PROMPT_DEFAULT: str = "Kamu adalah asisten AI yang membantu menjawab pertanyaan berdasarkan dokumen yang diberikan."

    # Chat State
    CHAT_STATE_REDIS_PREFIX: str = "chat_state:"
    CHAT_STATE_EXPIRE_SECONDS: int = 86400
    CHAT_HISTORY_MAX_MESSAGES: int = 10
    CHAT_HISTORY_KEEP_AFTER_SUMMARY: int = 2

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def cors_allow_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.CORS_ALLOW_ORIGINS.split(",")
            if origin.strip()
        ]


settings = Settings()
