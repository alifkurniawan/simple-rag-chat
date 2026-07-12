"""
Schemas untuk prompt endpoint.
"""
from pydantic import BaseModel, Field


class UpdatePromptRequest(BaseModel):
    prompt: str = Field(..., description="System prompt baru untuk AI")


class PromptResponse(BaseModel):
    prompt: str = Field(..., description="System prompt saat ini")


class UpdatePromptResponse(BaseModel):
    message: str = Field(..., description="Pesan konfirmasi")
