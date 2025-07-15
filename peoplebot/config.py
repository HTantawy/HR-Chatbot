"""Settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    llm_api_url: str
    llm_api_key: str
    llm_model: str
    policies_dir: str
    log_level: str
    hris_base_url: str
    hris_api_token: str
    hris_timeout_s: float
    hris_cache_ttl_s: float


def load_settings() -> Settings:
    return Settings(
        llm_api_url=os.environ.get("LLM_API_URL", "https://llm-gateway.acme.example/v1"),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_model=os.environ.get("LLM_MODEL", "acme-chat-medium"),
        policies_dir=os.environ.get("POLICIES_DIR", "policies"),
        log_level=os.environ.get("LOG_LEVEL", "INFO"),
        hris_base_url=os.environ.get("HRIS_BASE_URL", "https://hris.acme.example"),
        # Service account token from the secret store; required for leave balance questions.
        hris_api_token=os.environ.get("HRIS_API_TOKEN", ""),
        hris_timeout_s=float(os.environ.get("HRIS_TIMEOUT_S", "5")),
        hris_cache_ttl_s=float(os.environ.get("HRIS_CACHE_TTL_S", "900")),
    )
