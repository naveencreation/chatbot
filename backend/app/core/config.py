from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # Application
    app_name: str = Field(default="AI Knowledge Assistant", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    secret_key: str = Field(..., env="SECRET_KEY")
    allowed_hosts: str = Field(default="localhost", env="ALLOWED_HOSTS")

    # API Server
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")

    # Qdrant
    qdrant_host: str = Field(default="localhost", env="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, env="QDRANT_PORT")
    qdrant_collection_name: str = Field(default="knowledge_base", env="QDRANT_COLLECTION_NAME")
    qdrant_vector_size: int = Field(default=384, env="QDRANT_VECTOR_SIZE")

    # Embedding
    embedding_model_name: str = Field(default="BAAI/bge-small-en", env="EMBEDDING_MODEL_NAME")
    embedding_device: str = Field(default="cpu", env="EMBEDDING_DEVICE")

    # Gemini
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    gemini_model_name: str = Field(default="gemini-2.5-flash", env="GEMINI_MODEL_NAME")
    gemini_max_tokens: int = Field(default=1024, env="GEMINI_MAX_TOKENS")
    gemini_temperature: float = Field(default=0.2, env="GEMINI_TEMPERATURE")

    # Chunking
    chunk_size: int = Field(default=512, env="CHUNK_SIZE")
    chunk_overlap: int = Field(default=64, env="CHUNK_OVERLAP")

    # Redis (for sessions)
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # Retrieval
    retrieval_top_k: int = Field(default=5, env="RETRIEVAL_TOP_K")
    retrieval_score_threshold: float = Field(default=0.4, env="RETRIEVAL_SCORE_THRESHOLD")

    # Auth
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, env="JWT_EXPIRE_MINUTES")

    # Uploads
    upload_dir: str = Field(default="uploads", env="UPLOAD_DIR")
    max_upload_size_mb: int = Field(default=50, env="MAX_UPLOAD_SIZE_MB")

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/app.log", env="LOG_FILE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
