"""
Schemas untuk document endpoints.
"""
from pydantic import BaseModel, Field
from typing import List


class DocumentInfo(BaseModel):
    id: str = Field(..., description="ID unik dokumen (doc_id)")
    filename: str = Field(..., description="Nama file asli")
    chunk_count: int = Field(..., description="Jumlah chunk dokumen")


class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int


class UploadDocumentResponse(BaseModel):
    message: str
    filename: str
    chunk_count: int
