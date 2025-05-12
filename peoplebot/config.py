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
    # Only for local debugging of the redaction patterns. Production config must keep it on.
    redaction_enabled: bool


def load_settings() -> Settings:
    return Settings(
        llm_api_url=os.environ.get("LLM_API_URL", "https://llm-gateway.acme.example/v1"),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_model=os.environ.get("LLM_MODEL", "acme-chat-medium"),
        policies_dir=os.environ.get("POLICIES_DIR", "policies"),
        log_level=os.environ.get("LOG_LEVEL", "INFO"),
        redaction_enabled=os.environ.get("REDACTION_ENABLED", "true").lower() != "false",
    )
