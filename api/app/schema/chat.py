"""
Schemas untuk chat endpoints.
"""
from pydantic import BaseModel, Field
from typing import List


class ChatMessage(BaseModel):
    role: str = Field(..., description="'human' atau 'ai'")
    content: str


class ChatState(BaseModel):
    """State percakapan yang disimpan di Redis per session."""
    context: str = Field(default="")
    message: str = Field(default="")
    chat_history: List[ChatMessage] = Field(default_factory=list)
    summary: str = Field(default="")


class ChatRequest(BaseModel):
    message: str = Field(..., description="Pesan dari user")


class ChatHistoryResponse(BaseModel):
    session_id: str
    chat_history: List[ChatMessage]
    summary: str
