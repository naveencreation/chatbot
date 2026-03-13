import pytest
import tempfile
import os
from app.services.document_processor import DocumentProcessor
from app.core.exceptions import DocumentIngestionError


@pytest.fixture
def processor():
    return DocumentProcessor()


def test_split_into_chunks_basic(processor):
    text = " ".join(["word"] * 1000)
    chunks = processor.split_into_chunks(text)
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk.split()) <= processor.chunk_size


def test_split_into_chunks_empty_text(processor):
    chunks = processor.split_into_chunks("")
    assert chunks == []


def test_split_into_chunks_short_text(processor):
    text = "This is a short document."
    chunks = processor.split_into_chunks(text)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_extract_text_from_txt(processor):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("Hello world this is a test document.")
        tmp_path = f.name
    try:
        text = processor.extract_text(tmp_path)
        assert "Hello world" in text
    finally:
        os.remove(tmp_path)


def test_extract_text_unsupported_format(processor):
    with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
        f.write(b"data")
        tmp_path = f.name
    try:
        with pytest.raises(DocumentIngestionError):
            processor.extract_text(tmp_path)
    finally:
        os.remove(tmp_path)


def test_process_document_returns_chunks(processor):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write(" ".join(["word"] * 600))
        tmp_path = f.name
    try:
        chunks = processor.process_document(tmp_path, "test.txt")
        assert len(chunks) >= 1
        for chunk in chunks:
            assert chunk.text
            assert chunk.document_id
            assert chunk.filename == "test.txt"
    finally:
        os.remove(tmp_path)
