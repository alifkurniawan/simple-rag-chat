"""
ChromaDB client singleton.
Used by DocumentService to save and retrieve documents.

Initialization is called during startup in main.py (lifespan).
Uses HTTP mode to be compatible with Docker deployment.
"""
import chromadb
from app.config.settings import settings


class ChromaClient:
    def __init__(self):
        self._client = None

    def connect(self):
        """Establish connection to ChromaDB server (HTTP mode)."""
        self._client = chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )

    @property
    def client(self):
        """Return client instance. Raise error if not connected yet."""
        if self._client is None:
            raise RuntimeError("ChromaDB client is not connected. Call connect() first.")
        return self._client

    def get_or_create_collection(self, name: str):
        """Fetch or create a collection in ChromaDB."""
        return self.client.get_or_create_collection(name=name)


# Singleton instance
chroma_client = ChromaClient()
