from fastapi import APIRouter
from app.core.config import get_settings
from app.models.schemas import HealthResponse
from app.db.qdrant_client import get_qdrant_db
from app.services.embedding_service import EmbeddingService

router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse, summary="System health check")
async def health_check():
    db = get_qdrant_db()
    qdrant_ok = db.is_connected()
    embedding_service = EmbeddingService()
    embedding_loaded = embedding_service.is_loaded()
    return HealthResponse(
        status="ok" if qdrant_ok else "degraded",
        version=settings.app_version,
        qdrant_connected=qdrant_ok,
        embedding_model_loaded=embedding_loaded
    )
