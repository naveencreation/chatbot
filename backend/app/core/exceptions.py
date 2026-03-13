class KnowledgeAssistantError(Exception):
    """Base exception for all application errors."""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class DocumentIngestionError(KnowledgeAssistantError):
    """Raised when document ingestion fails."""
    def __init__(self, message: str):
        super().__init__(message, status_code=422)


class EmbeddingError(KnowledgeAssistantError):
    """Raised when embedding generation fails."""
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class RetrievalError(KnowledgeAssistantError):
    """Raised when vector retrieval fails."""
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class LLMError(KnowledgeAssistantError):
    """Raised when LLM API call fails."""
    def __init__(self, message: str):
        super().__init__(message, status_code=503)


class AuthenticationError(KnowledgeAssistantError):
    """Raised when authentication fails."""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class DocumentNotFoundError(KnowledgeAssistantError):
    """Raised when a requested document does not exist."""
    def __init__(self, document_id: str):
        super().__init__(f"Document {document_id} not found", status_code=404)


class InsufficientContextError(KnowledgeAssistantError):
    """Raised when retrieved context is insufficient to answer the query."""
    def __init__(self):
        super().__init__("Insufficient context found to answer this question.", status_code=200)
