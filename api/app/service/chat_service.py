"""
Service layer for managing conversations using LangGraph.

Flow:
1. Receive user message along with session_id (uid from JWT payload["sub"]).
2. Load conversation state from Redis.
3. Run pipeline:
   a. node_rag   : Retrieve context from DocumentService filtered by uid.
   b. node_llm   : Generate response using user prompt (scoped by uid) and streaming via SSE.
   c. node_summary: Summarize if history >= 10 messages.
4. Save state back to Redis.

Dependency Injection:
    DocumentService is injected through constructor (__init__).
    This eases testing (mocking DocumentService) and decoupling.

SERVICE LAYER RULES:
- Service MUST NOT import from routers.
- Service MUST NOT return HTTPException.
"""
import json
from typing import AsyncGenerator

from langchain_google_genai import ChatGoogleGenerativeAI

from app.config.settings import settings
from app.core.redis import redis_client
from app.schema.chat import ChatState, ChatMessage
from app.service.document_service import DocumentService
from app.service.prompt_service import prompt_service


class ChatService:
    """Service to handle conversations using LangGraph + RAG."""

    def __init__(self, document_service: DocumentService):
        """
        Args:
            document_service: Instance of DocumentService (dependency injection).
        """
        self._document_service = document_service
        self._llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            streaming=True,
        )

    # ─────────────────────────────────────────────
    # Redis State Management
    # ─────────────────────────────────────────────

    async def _load_state(self, session_id: str) -> ChatState:
        """
        Load state from Redis based on session_id (uid).
        Returns empty ChatState if not found (new session).
        """
        key = f"{settings.CHAT_STATE_REDIS_PREFIX}{session_id}"
        raw = await redis_client.get(key)
        if raw is None:
            return ChatState()
        data = json.loads(raw)
        return ChatState(**data)

    async def _save_state(self, session_id: str, state: ChatState):
        """Save state to Redis with expiry time."""
        key = f"{settings.CHAT_STATE_REDIS_PREFIX}{session_id}"
        await redis_client.set(
            key,
            state.model_dump_json(),
            expire=settings.CHAT_STATE_EXPIRE_SECONDS,
        )

    # ─────────────────────────────────────────────
    # LangGraph Nodes
    # ─────────────────────────────────────────────

    async def _node_rag(self, state: dict, session_id: str) -> dict:
        """
        RAG Node: Retrieve context from DocumentService using user's UID.

        Returns:
            Updated state dict with "context" key.
        """
        message = state.get("message", "")
        # Retrieve context scoped by session_id (which is user's UID)
        context = await self._document_service.retrieve_context(message, uid=session_id, k=5)
        return {**state, "context": context}

    async def _node_llm(self, state: dict, session_id: str, streamer_callback) -> dict:
        """
        LLM Node: Generate response with streaming.

        Build messages list for LLM using user-scoped system prompt.

        Args:
            state: Current conversation state.
            session_id: Firebase user UID (owner).
            streamer_callback: Async callable(token: str) to stream tokens.

        Returns:
            Updated state dict with new chat_history entries.
        """
        # Fetch user-scoped system prompt
        system_prompt = await prompt_service.get_prompt(session_id)
        message = state.get("message", "")
        context = state.get("context", "")
        summary = state.get("summary", "")
        chat_history = state.get("chat_history", [])

        # Build system content
        system_content = system_prompt
        if context:
            system_content += f"\n\nRelevant document context:\n{context}"
        if summary:
            system_content += f"\n\nPrevious conversation summary:\n{summary}"

        # Build messages list
        messages = [{"role": "system", "content": system_content}]
        for msg in chat_history:
            role = "user" if msg["role"] == "human" else msg.get("role", "assistant")
            messages.append({"role": role, "content": msg["content"]})
        messages.append({"role": "user", "content": message})

        # Stream from LLM
        full_response = ""
        async for chunk in self._llm.astream(messages):
            token = chunk.content
            if token:
                full_response += token
                await streamer_callback(token)

        # Append user message and AI response to history
        new_history = list(chat_history)
        new_history.append({"role": "human", "content": message})
        new_history.append({"role": "ai", "content": full_response})

        return {**state, "chat_history": new_history}

    async def _node_summary(self, state: dict) -> dict:
        """
        Summary Node: Summarize conversation when chat history exceeds threshold.

        Saves new summary and keeps only last N messages.
        """
        chat_history = state.get("chat_history", [])
        if len(chat_history) < settings.CHAT_HISTORY_MAX_MESSAGES:
            return state

        # Summarize using LLM
        history_text = "\n".join(
            f"{msg['role']}: {msg['content']}" for msg in chat_history
        )
        summary_prompt = (
            "Create a brief summary in English of the following conversation history. "
            "Highlight key facts, context, or decisions that should be remembered:\n\n"
            f"{history_text}"
        )
        summary_response = await self._llm.ainvoke(summary_prompt)
        new_summary = summary_response.content

        # Keep last N messages
        kept_history = chat_history[-settings.CHAT_HISTORY_KEEP_AFTER_SUMMARY:]

        return {**state, "summary": new_summary, "chat_history": kept_history}

    # ─────────────────────────────────────────────
    # Public Methods
    # ─────────────────────────────────────────────

    async def stream_chat(
        self, session_id: str, message: str
    ) -> AsyncGenerator[str, None]:
        """
        Main entrypoint for chat with SSE streaming.

        Flow:
        1. Load state from Redis.
        2. Yield SSE "start" event.
        3. Run RAG Node.
        4. Run LLM Node (streaming tokens).
        5. Run Summary Node.
        6. Save updated state back to Redis.
        7. Yield SSE "done" event.

        Args:
            session_id: Firebase User UID.
            message: User query.

        Yields:
            str: SSE event payload in JSON format.
        """
        state = await self._load_state(session_id)
        state_dict = state.model_dump()
        state_dict["chat_history"] = [msg.model_dump() for msg in state.chat_history]
        state_dict["message"] = message

        # SSE: start
        yield json.dumps({"data": "", "type": "start"})

        # Node: RAG
        state_dict = await self._node_rag(state_dict, session_id)

        # Node: LLM
        collected_tokens = []

        async def collect_token(token: str):
            collected_tokens.append(token)

        state_dict = await self._node_llm(state_dict, session_id, collect_token)

        # Stream tokens
        for token in collected_tokens:
            yield json.dumps({"data": token, "type": "stream"})

        # Node: Summary
        state_dict = await self._node_summary(state_dict)

        # Save state (excluding transient request details)
        state_to_save = ChatState(
            context=state_dict.get("context", ""),
            message="",
            chat_history=[ChatMessage(**msg) for msg in state_dict.get("chat_history", [])],
            summary=state_dict.get("summary", ""),
        )
        await self._save_state(session_id, state_to_save)

        # SSE: done
        yield json.dumps({"data": "", "type": "done"})

    async def get_chat_history(self, session_id: str) -> dict:
        """
        Retrieve chat history by session ID.

        Args:
            session_id: Firebase user UID.

        Returns:
            dict: { session_id, chat_history, summary }
        """
        state = await self._load_state(session_id)
        return {
            "session_id": session_id,
            "chat_history": [msg.model_dump() for msg in state.chat_history],
            "summary": state.summary,
        }


# Singleton instance
from app.service.document_service import document_service as _document_service
chat_service = ChatService(document_service=_document_service)
