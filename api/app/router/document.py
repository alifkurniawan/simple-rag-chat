"""
Router for document endpoints.

Endpoints:
    GET  /rag-documents    - Retrieve list of uploaded documents for the authenticated user.
    POST /rag-documents    - Upload a new document (PDF/TXT) associated with the authenticated user.

All endpoints require JWT Authorization.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from app.schema.document import DocumentListResponse, DocumentInfo, UploadDocumentResponse
from app.service.document_service import document_service
from app.dependency.auth import get_current_user

router = APIRouter()


@router.get("", response_model=DocumentListResponse)
async def get_documents(current_user: dict = Depends(get_current_user)):
    """Retrieve list of all documents belonging to the authenticated user."""
    uid = current_user.get("sub")
    try:
        documents = document_service.get_documents(uid)
        return DocumentListResponse(
            documents=[DocumentInfo(**doc) for doc in documents],
            total=len(documents),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch documents: {str(e)}",
        )


@router.post("", response_model=UploadDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Upload document for RAG (PDF or TXT) associated with the authenticated user.
    Document is chunked, embedded, and stored in ChromaDB.
    """
    uid = current_user.get("sub")
    try:
        file_bytes = await file.read()
        result = await document_service.upload_document(file_bytes, file.filename, uid)
        return UploadDocumentResponse(
            message="Document uploaded and processed successfully.",
            filename=result["filename"],
            chunk_count=result["chunk_count"],
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}",
        )
