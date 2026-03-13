from fastapi import APIRouter, HTTPException
from app.core.exceptions import RetrievalError
from app.core.logging import get_logger
from app.models.schemas import DocumentListResponse, DeleteDocumentResponse, DocumentMetadata
from app.db import qdrant_client
from datetime import datetime

router = APIRouter()
logger = get_logger(__name__)


@router.get("/documents", response_model=DocumentListResponse, summary="List all indexed documents")
async def list_documents(page: int = 1, limit: int = 20):
    try:
        db = qdrant_client.get_qdrant_db()
        docs, total = db.list_documents(page=page, limit=limit)
        metadata_list = [
            DocumentMetadata(
                document_id=d["document_id"],
                filename=d["filename"],
                file_type=d["filename"].rsplit(".", 1)[-1] if "." in d["filename"] else "unknown",
                chunk_count=d.get("chunk_count", 0),
                upload_date=d.get("upload_date"),
                collection_name="knowledge_base"
            )
            for d in docs
        ]
        return DocumentListResponse(documents=metadata_list, total=total, page=page, page_size=limit)
    except RetrievalError as e:
        raise HTTPException(status_code=500, detail=e.message)


@router.delete("/documents/{document_id}", response_model=DeleteDocumentResponse, summary="Delete a document by ID")
async def delete_document(document_id: str):
    try:
        db = qdrant_client.get_qdrant_db()
        db.delete_by_document_id(document_id)
        logger.info("document_deleted", document_id=document_id)
        return DeleteDocumentResponse(document_id=document_id, message=f"Document {document_id} deleted successfully.")
    except RetrievalError as e:
        raise HTTPException(status_code=500, detail=e.message)
