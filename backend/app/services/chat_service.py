from typing import List, Dict, Optional
from app.core.config import get_settings
from app.core.exceptions import LLMError, RetrievalError, InsufficientContextError
from app.core.logging import get_logger
from app.services.embedding_service import get_embedding_service
from app.services import llm_service
from app.services.conversation_service import get_conversation_service
from app.db import qdrant_client
from app.models.schemas import SourceReference

logger = get_logger(__name__)
settings = get_settings()


class ChatService:
    """Encapsulates all logic required to handle a chat query."""

    def __init__(self):
        self.embedding_service = get_embedding_service()
        # use module import so tests can patch get_llm_service
        self.llm_service = llm_service.get_llm_service()
        self.conversation_service = get_conversation_service()
        # do not cache db here; fetch on each operation so tests can swap mocks

    async def generate_embeddings(self, text: str) -> List[float]:
        # embedding model is CPU/GPU bound; run in thread pool
        from fastapi.concurrency import run_in_threadpool
        return await run_in_threadpool(self.embedding_service.embed_query, text)

    async def search_documents(self, vector: List[float]) -> List[Dict]:
        # qdrant client may perform blocking I/O; fetch fresh instance each time
        from fastapi.concurrency import run_in_threadpool
        db = qdrant_client.get_qdrant_db()
        return await run_in_threadpool(
            db.search,
            vector,
            settings.retrieval_top_k,
            settings.retrieval_score_threshold,
        )

    def generate_response(
        self,
        query: str,
        context_chunks: List[Dict],
        conversation_history: List[Dict],
    ) -> str:
        if not context_chunks:
            return "I don't have enough information in the provided documents to answer this question."
        try:
            answer = self.llm_service.generate_answer(
                query=query,
                context_chunks=context_chunks,
                conversation_history=conversation_history,
            )
        except InsufficientContextError as e:
            answer = e.message
        return answer

    async def handle_chat(self, query: str, session_id: Optional[str]) -> Dict:
        # manage session
        sid = self.conversation_service.get_or_create_session(session_id)
        history = self.conversation_service.get_history(sid)

        # embeddings and search
        # use unified embedding method
        vector = await self.generate_embeddings(query)
        chunks = await self.search_documents(vector)

        # response construction
        answer = self.generate_response(query, chunks, history)
        sources = [
            SourceReference(
                document_name=chunk["filename"],
                chunk_index=chunk["chunk_index"],
                score=round(chunk["score"], 4),
                text_preview=chunk["text"][:200],
            )
            for chunk in chunks
        ]

        # update conversation
        self.conversation_service.add_message(sid, "user", query)
        self.conversation_service.add_message(sid, "assistant", answer)

        logger.info("chat_success", session_id=sid, query_length=len(query), sources_count=len(sources))
        return {
            "answer": answer,
            "sources": sources,
            "session_id": sid,
            "query": query,
        }


_service_instance: Optional[ChatService] = None



def get_chat_service() -> ChatService:
    global _service_instance
    if _service_instance is None:
        _service_instance = ChatService()
    return _service_instance
