import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import MagicMock, patch

# prevent expensive imports by stubbing modules before they load
import sys
sys.modules['qdrant_client'] = MagicMock()

# prevent importing sentence_transformers during tests by inserting dummy module
from unittest.mock import MagicMock
sys.modules["sentence_transformers"] = MagicMock()
sys.modules["sentence_transformers.SentenceTransformer"] = MagicMock()

# patch Qdrant client globally before app import
# create a fake module object so that importing it does not execute real code
_qmod = MagicMock()
sys.modules['app.db.qdrant_client'] = _qmod
_dummy_db = MagicMock()
_dummy_db.is_connected.return_value = True
_dummy_db.search.return_value = []
_dummy_db.list_documents.return_value = []
_dummy_db.delete_by_document_id.return_value = 1
_qmod.get_qdrant_db = lambda: _dummy_db

# patch LLM service globally to avoid real API calls
import app.services.llm_service as _lsmod
_dummy_llm = MagicMock()
_dummy_llm.generate_answer.return_value = "This is a test answer."
_lsmod.get_llm_service = lambda: _dummy_llm

from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_embedding_service():
    with patch("app.services.embedding_service.get_embedding_service") as mock:
        service = MagicMock()
        service.embed_query.return_value = [0.1] * 384
        service.embed_texts.return_value = [[0.1] * 384]
        mock.return_value = service
        yield service


@pytest.fixture
def mock_qdrant_db():
    # patch both the factory in qdrant_client and the imported reference in routes
    with patch("app.db.qdrant_client.get_qdrant_db") as mock_client, \
         patch("app.api.routes.chat.get_qdrant_db") as mock_chat:
        db = MagicMock()
        db.is_connected.return_value = True
        db.search.return_value = [
            {"text": "Sample context text.", "filename": "test.pdf", "chunk_index": 0, "document_id": "doc-1", "score": 0.95}
        ]
        # documents route expects a tuple of (list, total)
        db.list_documents.return_value = ([], 0)
        db.delete_by_document_id.return_value = 1
        mock_client.return_value = db
        mock_chat.return_value = db
        yield db


@pytest.fixture
def mock_llm_service():
    with patch("app.services.llm_service.get_llm_service") as mock:
        service = MagicMock()
        service.generate_answer.return_value = "This is a test answer."
        mock.return_value = service
        yield service
