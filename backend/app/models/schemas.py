from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class SourceReference(BaseModel):
    document_name: str
    chunk_index: int
    score: float
    text_preview: str


class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    collection_name: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceReference]
    session_id: str
    query: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    file_type: str
    chunk_count: int
    upload_date: datetime
    collection_name: str


class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]
    total: int
    page: Optional[int] = None
    page_size: Optional[int] = None


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    chunk_count: int
    message: str


class DeleteDocumentResponse(BaseModel):
    document_id: str
    message: str


class HealthResponse(BaseModel):
    status: str
    version: str
    qdrant_connected: bool
    embedding_model_loaded: bool


class FeedbackRequest(BaseModel):
    session_id: str
    message_index: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    message: str
    session_id: str
