from typing import List
from app.core.config import get_settings
from app.core.exceptions import EmbeddingError
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_model(self) -> None:
        if self._model is None:
            logger.info("loading_embedding_model", model=settings.embedding_model_name)
            try:
                # import locally to avoid heavy dependency at import time
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(
                    settings.embedding_model_name,
                    device=settings.embedding_device
                )
                logger.info("embedding_model_loaded", model=settings.embedding_model_name)
            except Exception as e:
                raise EmbeddingError(f"Failed to load embedding model: {str(e)}")

    def is_loaded(self) -> bool:
        return self._model is not None

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if self._model is None:
            self.load_model()
        if not texts:
            return []
        try:
            embeddings = self._model.encode(
                texts,
                normalize_embeddings=True,
                show_progress_bar=False,
                batch_size=32
            )
            return embeddings.tolist()
        except Exception as e:
            raise EmbeddingError(f"Failed to generate embeddings: {str(e)}")

    def embed_query(self, query: str) -> List[float]:
        results = self.embed_texts([query])
        if not results:
            raise EmbeddingError("Embedding returned empty result for query")
        return results[0]

    def generate_embeddings(self, inputs):
        """Unified front for query or list of texts."""
        if isinstance(inputs, str):
            return self.embed_query(inputs)
        elif isinstance(inputs, list):
            return self.embed_texts(inputs)
        else:
            raise EmbeddingError("Unsupported input type for embeddings")


def get_embedding_service() -> EmbeddingService:
    service = EmbeddingService()
    if not service.is_loaded():
        service.load_model()
    return service
