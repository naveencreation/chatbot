import os
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
import aiofiles

from app.core.config import get_settings
from app.core.exceptions import DocumentIngestionError, EmbeddingError, RetrievalError
from app.core.logging import get_logger
from app.models.schemas import IngestResponse
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import get_embedding_service
from app.db.qdrant_client import get_qdrant_db
from app.workers.ingest_worker import run_embedding_and_store

# helper executed in background or threadpool

def _background_ingest(file_path: str, filename: str):
    try:
        processor = DocumentProcessor()
        chunks = processor.process_document(file_path, filename)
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
    finally:
        try:
            os.remove(file_path)
        except Exception:
            pass

router = APIRouter()
logger = get_logger(__name__)
settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".html"}


@router.post("/ingest", response_model=IngestResponse, summary="Ingest a document into the knowledge base")
async def ingest_document(file: UploadFile = File(...), background: BackgroundTasks = None):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=422, detail=f"Unsupported file type '{suffix}'. Allowed: {ALLOWED_EXTENSIONS}")

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    temp_filename = f"{uuid.uuid4()}{suffix}"
    temp_path = upload_dir / temp_filename

    try:
        content = await file.read()
        if len(content) > max_bytes:
            raise HTTPException(status_code=413, detail=f"File exceeds maximum size of {settings.max_upload_size_mb}MB")

        async with aiofiles.open(temp_path, "wb") as f:
            await f.write(content)

        # enqueue background job
        if background is not None:
            background.add_task(_background_ingest, str(temp_path), file.filename)
        else:
            # fallback synchronous run
            from fastapi.concurrency import run_in_threadpool
            await run_in_threadpool(_background_ingest, str(temp_path), file.filename)

        logger.info("ingest_queued", filename=file.filename)
        return IngestResponse(
            document_id="",
            filename=file.filename,
            chunk_count=0,
            message=f"Document '{file.filename}' queued for ingestion."
        )

    except (DocumentIngestionError, EmbeddingError, RetrievalError) as e:
        logger.error("ingest_failed", filename=file.filename, error=str(e))
        raise HTTPException(status_code=e.status_code, detail=e.message)
