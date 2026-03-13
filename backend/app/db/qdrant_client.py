from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from qdrant_client.http.exceptions import UnexpectedResponse

from app.core.config import get_settings
from app.core.exceptions import RetrievalError
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class QdrantDB:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            timeout=30
        )
        self.collection_name = settings.qdrant_collection_name
        self.vector_size = settings.qdrant_vector_size

    def is_connected(self) -> bool:
        try:
            self.client.get_collections()
            return True
        except Exception:
            return False

    def ensure_collection_exists(self) -> None:
        try:
            existing = [c.name for c in self.client.get_collections().collections]
            if self.collection_name not in existing:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=qdrant_models.VectorParams(
                        size=self.vector_size,
                        distance=qdrant_models.Distance.COSINE
                    )
                )
                logger.info("collection_created", collection=self.collection_name)
            else:
                logger.info("collection_exists", collection=self.collection_name)
        except Exception as e:
            raise RetrievalError(f"Failed to ensure collection exists: {str(e)}")

    def upsert_chunks(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]) -> int:
        points = []
        for chunk, embedding in zip(chunks, embeddings):
            point = qdrant_models.PointStruct(
                id=chunk["chunk_id"],
                vector=embedding,
                payload={
                    "text": chunk["text"],
                    "document_id": chunk["document_id"],
                    "filename": chunk["filename"],
                    "chunk_index": chunk["chunk_index"],
                    "upload_date": chunk.get("upload_date")
                }
            )
            points.append(point)
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points,
                wait=True
            )
            logger.info("chunks_upserted", count=len(points))
            return len(points)
        except Exception as e:
            raise RetrievalError(f"Failed to upsert chunks: {str(e)}")

    def search(self, query_vector: List[float], top_k: int = 5, score_threshold: float = 0.4) -> List[Dict]:
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                score_threshold=score_threshold,
                with_payload=True
            )
            return [
                {
                    "text": r.payload["text"],
                    "document_id": r.payload["document_id"],
                    "filename": r.payload["filename"],
                    "chunk_index": r.payload["chunk_index"],
                    "score": r.score
                }
                for r in results
            ]
        except Exception as e:
            raise RetrievalError(f"Vector search failed: {str(e)}")

    def delete_by_document_id(self, document_id: str) -> int:
        try:
            result = self.client.delete(
                collection_name=self.collection_name,
                points_selector=qdrant_models.FilterSelector(
                    filter=qdrant_models.Filter(
                        must=[
                            qdrant_models.FieldCondition(
                                key="document_id",
                                match=qdrant_models.MatchValue(value=document_id)
                            )
                        ]
                    )
                ),
                wait=True
            )
            logger.info("chunks_deleted", document_id=document_id)
            return 1
        except Exception as e:
            raise RetrievalError(f"Failed to delete document {document_id}: {str(e)}")

    def list_documents(self, page: int = 1, limit: int = 20) -> (List[Dict], int):
        try:
            offset = (page - 1) * limit
            records, retrieved = self.client.scroll(
                collection_name=self.collection_name,
                offset=offset,
                limit=limit,
                with_payload=True,
                with_vectors=False
            )
            # total count requires separate call
            info = self.client.get_collections()
            # naive: count points not simple, use retrieved as total for now
            seen = {}
            for record in records:
                payload = record.payload
                doc_id = payload.get("document_id")
                if not doc_id:
                    continue
                entry = seen.setdefault(doc_id, {
                    "document_id": doc_id,
                    "filename": payload.get("filename", ""),
                    "chunk_count": 0,
                    "upload_date": None,
                })
                entry["chunk_count"] += 1
                ud = payload.get("upload_date")
                if ud:
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(ud)
                        if entry["upload_date"] is None or dt < entry["upload_date"]:
                            entry["upload_date"] = dt
                    except Exception:
                        pass
            out = []
            for ent in seen.values():
                out.append({
                    "document_id": ent["document_id"],
                    "filename": ent["filename"],
                    "chunk_count": ent["chunk_count"],
                    "upload_date": ent["upload_date"].isoformat() if ent["upload_date"] else None,
                })
            # using retrieved as total count estimate
            total = retrieved
            return out, total
        except Exception as e:
            raise RetrievalError(f"Failed to list documents: {str(e)}")


_qdrant_db_instance = None


def get_qdrant_db() -> QdrantDB:
    global _qdrant_db_instance
    if _qdrant_db_instance is None:
        _qdrant_db_instance = QdrantDB()
        _qdrant_db_instance.ensure_collection_exists()
    return _qdrant_db_instance
