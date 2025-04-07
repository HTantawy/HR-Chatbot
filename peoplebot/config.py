"""Settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    llm_api_url: str
    llm_api_key: str
    llm_model: str
    embedding_model: str
    policies_dir: str
    retrieval_top_k: int
    retrieval_min_similarity: float
    log_level: str


def load_settings() -> Settings:
    return Settings(
        llm_api_url=os.environ.get("LLM_API_URL", "https://llm-gateway.acme.example/v1"),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_model=os.environ.get("LLM_MODEL", "acme-chat-medium"),
        embedding_model=os.environ.get("EMBEDDING_MODEL", "acme-embed-small"),
        policies_dir=os.environ.get("POLICIES_DIR", "policies"),
        retrieval_top_k=int(os.environ.get("RETRIEVAL_TOP_K", "3")),
        retrieval_min_similarity=float(os.environ.get("RETRIEVAL_MIN_SIMILARITY", "0.75")),
        log_level=os.environ.get("LOG_LEVEL", "INFO"),
    )
