from fastapi import APIRouter, HTTPException
from app.core.config import get_settings
from app.core.exceptions import LLMError, RetrievalError
from app.core.logging import get_logger
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chat_service import get_chat_service
# imported for compatibility with tests that patch this name
from app.db.qdrant_client import get_qdrant_db

router = APIRouter()
logger = get_logger(__name__)
settings = get_settings()


@router.post("/chat", response_model=ChatResponse, summary="Query the knowledge base")
async def chat(request: ChatRequest):
    service = get_chat_service()
    try:
        result = await service.handle_chat(request.query, request.session_id)
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            session_id=result["session_id"],
            query=result["query"],
        )
    except (LLMError, RetrievalError) as e:
        logger.error("chat_failed", error=str(e))
        raise HTTPException(status_code=e.status_code, detail=e.message)
