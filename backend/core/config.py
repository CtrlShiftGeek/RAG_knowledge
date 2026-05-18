from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    APP_NAME: str = "Enterprise RAG Knowledge Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database - Use SQLite by default (no setup needed)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./rag_assistant.db"
    )
    DATABASE_URL_SYNC: str = os.getenv(
        "DATABASE_URL_SYNC",
        "sqlite:///./rag_assistant.db"
    )

    # Redis - Use in-memory if not available
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    USE_IN_MEMORY: bool = os.getenv("USE_IN_MEMORY", "true").lower() == "true"

    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "super-secret-key-change-in-production-very-important"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # LLM Configuration
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    DEFAULT_MODEL: str = "deepseek/deepseek-chat"
    FALLBACK_MODEL: str = "meta-llama/llama-3-8b-instruct"
    
    # Demo mode - uses simple responses without LLM
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "true").lower() == "true"

    # Embedding Configuration
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    EMBEDDING_DEVICE: str = "cpu"
    EMBEDDING_DIM: int = 384

    FAISS_INDEX_PATH: str = "./faiss_index"
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 50

    BM25_TOP_K: int = 20
    FAISS_TOP_K: int = 20
    RERANK_TOP_K: int = 5

    MEMORY_MAX_MESSAGES: int = 10
    MEMORY_WINDOW_MESSAGES: int = 5

    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()