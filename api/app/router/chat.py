"""
Router for chat endpoints.

Endpoints:
    GET  /chats      - Fetch chat history (session_id from JWT sub claim).
    POST /chats      - Send message, receive streaming response via SSE.

All endpoints require JWT Authorization.

SSE format per event:
    { "data": string, "type": "start" | "stream" | "done" }
"""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sse_starlette.sse import EventSourceResponse

from app.schema.chat import ChatRequest, ChatHistoryResponse, ChatMessage
from app.service.chat_service import chat_service
from app.dependency.auth import get_current_user

router = APIRouter()


@router.get("", response_model=ChatHistoryResponse)
async def get_chat_history(current_user: dict = Depends(get_current_user)):
    """
    Retrieve conversation history based on session_id (uid from JWT sub claim).
    """
    session_id = current_user.get("sub")
    try:
        result = await chat_service.get_chat_history(session_id)
        return ChatHistoryResponse(
            session_id=result["session_id"],
            chat_history=[ChatMessage(**msg) for msg in result["chat_history"]],
            summary=result["summary"],
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch chat history: {str(e)}",
        )


@router.post("")
async def chat(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Send query to AI and receive response via SSE streaming.

    Request body:
        message (str): User message.

    Response:
        SSE stream. Each event payload format:
        { "data": string, "type": "start" | "stream" | "done" }
    """
    session_id = current_user.get("sub")

    async def event_generator():
        try:
            async for event_data in chat_service.stream_chat(session_id, request.message):
                yield {"data": event_data}
        except Exception as e:
            yield {"data": json.dumps({"data": str(e), "type": "error"})}

    return EventSourceResponse(event_generator())
