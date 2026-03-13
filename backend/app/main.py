from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.api.middleware.logging_middleware import RequestLoggingMiddleware

from app.core.config import get_settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import KnowledgeAssistantError
from app.api.routes import chat, ingest, documents, health
from app.db.qdrant_client import get_qdrant_db
from app.services.embedding_service import get_embedding_service

settings = get_settings()
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("application_starting", version=settings.app_version)
    try:
        db = get_qdrant_db()
        db.ensure_collection_exists()
        logger.info("qdrant_connected", host=settings.qdrant_host, port=settings.qdrant_port)
    except Exception as e:
        logger.error("qdrant_connection_failed", error=str(e))
    try:
        get_embedding_service()
        logger.info("embedding_model_loaded", model=settings.embedding_model_name)
    except Exception as e:
        logger.error("embedding_model_load_failed", error=str(e))
    logger.info("application_ready")
    yield
    logger.info("application_shutting_down")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="RAG-Based Conversational Documentation System",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# request logging middleware must be added after CORS
app.add_middleware(RequestLoggingMiddleware)


@app.exception_handler(KnowledgeAssistantError)
async def knowledge_assistant_exception_handler(request: Request, exc: KnowledgeAssistantError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "error_type": type(exc).__name__}
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error("unhandled_exception", error=str(exc), path=str(request.url))
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred."})


app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(ingest.router, prefix="/api/v1", tags=["Ingestion"])
app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])
