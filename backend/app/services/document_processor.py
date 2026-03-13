import uuid
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

import PyPDF2

from app.core.config import get_settings
from app.core.exceptions import DocumentIngestionError
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class DocumentChunk:
    def __init__(self, text: str, chunk_index: int, document_id: str, filename: str):
        self.text = text
        self.chunk_index = chunk_index
        self.document_id = document_id
        self.filename = filename
        self.chunk_id = str(uuid.uuid4())


class DocumentProcessor:
    def __init__(self):
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap

    def extract_text_from_pdf(self, file_path: str) -> str:
        text_parts = []
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text.strip())
        except Exception as e:
            raise DocumentIngestionError(f"Failed to extract text from PDF {file_path}: {str(e)}")
        return "\n\n".join(text_parts)

    def extract_text_from_txt(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            raise DocumentIngestionError(f"Failed to read text file {file_path}: {str(e)}")

    def extract_text(self, file_path: str) -> str:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif suffix in [".txt", ".md", ".html"]:
            return self.extract_text_from_txt(file_path)
        else:
            raise DocumentIngestionError(f"Unsupported file type: {suffix}. Supported: .pdf, .txt, .md, .html")

    def split_into_chunks(self, text: str) -> List[str]:
        if not text.strip():
            return []
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            end = start + self.chunk_size
            chunk = " ".join(words[start:end])
            if chunk.strip():
                chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap
        return chunks

    def process_document(self, file_path: str, filename: str) -> List[DocumentChunk]:
        document_id = str(uuid.uuid4())
        logger.info("processing_document", filename=filename, document_id=document_id)
        text = self.extract_text(file_path)
        if not text.strip():
            raise DocumentIngestionError(f"No text could be extracted from {filename}")
        raw_chunks = self.split_into_chunks(text)
        if not raw_chunks:
            raise DocumentIngestionError(f"Document {filename} produced no chunks after splitting")
        chunks = [
            DocumentChunk(
                text=chunk_text,
                chunk_index=i,
                document_id=document_id,
                filename=filename
            )
            for i, chunk_text in enumerate(raw_chunks)
        ]
        logger.info("document_processed", filename=filename, chunk_count=len(chunks))
        return chunks
