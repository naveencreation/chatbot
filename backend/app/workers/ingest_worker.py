from typing import List
from app.core.logging import get_logger
from app.services.document_processor import DocumentChunk
from app.services.embedding_service import get_embedding_service
from app.db.qdrant_client import get_qdrant_db

logger = get_logger(__name__)


def run_embedding_and_store(chunks: List[DocumentChunk], filename: str) -> None:
    """Run embedding generation and vector storage as a background task."""
    try:
        logger.info("background_ingest_start", filename=filename, chunk_count=len(chunks))
        embedding_service = get_embedding_service()
        texts = [c.text for c in chunks]
        embeddings = embedding_service.generate_embeddings(texts)
        db = get_qdrant_db()
        from datetime import datetime
        now = datetime.utcnow().isoformat()
        chunk_dicts = [
            {
                "chunk_id": c.chunk_id,
                "text": c.text,
                "document_id": c.document_id,
                "filename": c.filename,
                "chunk_index": c.chunk_index,
                "upload_date": now,
            }
            for c in chunks
        ]
        db.upsert_chunks(chunk_dicts, embeddings)
        logger.info("background_ingest_complete", filename=filename, chunk_count=len(chunks))
    except Exception as e:
        logger.error("background_ingest_failed", filename=filename, error=str(e))
