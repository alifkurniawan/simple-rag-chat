"""
Service layer for managing RAG documents.

Upload Flow:
1. Receive file bytes + filename + owner UID from router.
2. Parse file into text (PDF or TXT).
3. Split text into chunks using RecursiveCharacterTextSplitter.
4. Embed chunks using SentenceTransformerEmbeddings (Sentence-Transformer).
5. Save to ChromaDB with metadata (filename, doc_id, chunk_index, owner_uid).

Retrieval Flow:
- retrieve_context(query, uid) -> fetch top-k relevant chunks filtered by owner_uid -> return combined string.

SERVICE LAYER RULES:
- Service MUST NOT import from routers.
- Service MUST NOT return HTTPException.
- Raise ValueError for invalid inputs.
"""
import io
import uuid

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from app.config.settings import settings
from app.core.chroma import chroma_client


class DocumentService:
    """Service to upload, chunk, embed, and retrieve documents filtered by user."""

    def __init__(self):
        self._embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL_NAME
        )
        self._text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )

    def _parse_file(self, file_bytes: bytes, filename: str) -> str:
        """
        Extract text from file.
        Supports: .pdf, .txt

        Args:
            file_bytes: File contents in bytes.
            filename: Original file name (used to detect type).

        Returns:
            str: Extracted text.

        Raises:
            ValueError: If file type is not supported.
        """
        filename_lower = filename.lower()

        if filename_lower.endswith(".pdf"):
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
            return text

        elif filename_lower.endswith(".txt"):
            return file_bytes.decode("utf-8")

        else:
            raise ValueError(
                f"Unsupported file type: '{filename}'. Use PDF or TXT."
            )

    async def upload_document(self, file_bytes: bytes, filename: str, uid: str) -> dict:
        """
        Upload and process document into ChromaDB, owned by uid.

        Steps:
        1. Parse file -> text.
        2. Split text -> chunks.
        3. Create Document objects with metadata including owner_uid.
        4. Embed and save to ChromaDB via LangChain Chroma wrapper.

        Args:
            file_bytes: File content.
            filename: Original file name.
            uid: Owner Firebase UID.

        Returns:
            dict: { filename, chunk_count, doc_id }

        Raises:
            ValueError: If file type unsupported or content empty.
        """
        text = self._parse_file(file_bytes, filename)
        if not text.strip():
            raise ValueError("File does not contain readable text.")

        chunks = self._text_splitter.split_text(text)
        if not chunks:
            raise ValueError("Document could not be split into chunks.")

        doc_id = str(uuid.uuid4())
        documents = [
            Document(
                page_content=chunk,
                metadata={
                    "filename": filename,
                    "doc_id": doc_id,
                    "chunk_index": i,
                    "owner_uid": uid,
                },
            )
            for i, chunk in enumerate(chunks)
        ]

        # Save to ChromaDB using LangChain Chroma wrapper
        vectorstore = Chroma(
            client=chroma_client.client,
            collection_name=settings.CHROMA_COLLECTION_NAME,
            embedding_function=self._embeddings,
        )
        vectorstore.add_documents(documents)

        return {
            "filename": filename,
            "chunk_count": len(chunks),
            "doc_id": doc_id,
        }

    def get_documents(self, uid: str) -> list:
        """
        Retrieve list of saved documents grouped by doc_id, owned by uid.

        Args:
            uid: Owner Firebase UID.

        Returns:
            list: List of { id, filename, chunk_count }.
        """
        collection = chroma_client.get_or_create_collection(
            settings.CHROMA_COLLECTION_NAME
        )
        # Fetch only metadata belonging to current user
        result = collection.get(
            where={"owner_uid": uid},
            include=["metadatas"]
        )

        docs_map = {}
        for meta in result.get("metadatas", []):
            doc_id = meta.get("doc_id", "unknown")
            filename = meta.get("filename", "unknown")
            if doc_id not in docs_map:
                docs_map[doc_id] = {
                    "id": doc_id,
                    "filename": filename,
                    "chunk_count": 0,
                }
            docs_map[doc_id]["chunk_count"] += 1

        return list(docs_map.values())

    def get_retriever(self, uid: str, k: int = 5):
        """
        Create LangChain retriever from ChromaDB filtered by user UID.

        Args:
            uid: Owner Firebase UID.
            k: Number of documents to retrieve.

        Returns:
            LangChain BaseRetriever object.
        """
        vectorstore = Chroma(
            client=chroma_client.client,
            collection_name=settings.CHROMA_COLLECTION_NAME,
            embedding_function=self._embeddings,
        )
        return vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": k,
                "filter": {"owner_uid": uid}
            },
        )

    async def retrieve_context(self, query: str, uid: str, k: int = 5) -> str:
        """
        Fetch relevant context from ChromaDB filtered by owner UID.

        Args:
            query: Question/message from user.
            uid: Owner Firebase UID.
            k: Number of chunks to retrieve.

        Returns:
            str: Combined page content from relevant chunks, separated by double newlines.
                 Returns empty string if no relevant docs found.
        """
        retriever = self.get_retriever(uid=uid, k=k)
        docs = await retriever.ainvoke(query)
        if not docs:
            return ""
        return "\n\n".join(doc.page_content for doc in docs)


# Singleton instance
document_service = DocumentService()
