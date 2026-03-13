import pytest
import io
from fastapi import status


@pytest.mark.asyncio
async def test_health_endpoint(client, mock_qdrant_db):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ("ok", "degraded")


@pytest.mark.asyncio
async def test_chat_endpoint_success(client, mock_embedding_service, mock_qdrant_db, mock_llm_service):
    # simulate retrieved chunks so LLM is invoked
    mock_qdrant_db.search.return_value = [{"text": "foo", "filename": "f.pdf", "chunk_index": 0, "document_id": "doc", "score": 0.9}]
    payload = {"query": "hello"}
    response = await client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert data["answer"] == "This is a test answer."


@pytest.mark.asyncio
async def test_chat_endpoint_no_context(client, mock_embedding_service, mock_qdrant_db, mock_llm_service):
    # simulate Qdrant returning no chunks
    mock_qdrant_db.search.return_value = []
    payload = {"query": "no context"}
    response = await client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "I don't have enough information" in data["answer"]


@pytest.mark.asyncio
async def test_ingest_unsupported_file(client):
    file_content = io.BytesIO(b"dummy")
    response = await client.post(
        "/api/v1/ingest",
        files={"file": ("test.xyz", file_content, "application/octet-stream")},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_documents_list_endpoint(client, mock_qdrant_db):
    response = await client.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data


@pytest.mark.asyncio
async def test_delete_document_endpoint(client, mock_qdrant_db):
    response = await client.delete("/api/v1/documents/doc-1")
    assert response.status_code == 200
    data = response.json()
    assert data["document_id"] == "doc-1"

