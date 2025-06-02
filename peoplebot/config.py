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
    servicenow_base_url: str
    servicenow_api_token: str


def load_settings() -> Settings:
    return Settings(
        llm_api_url=os.environ.get("LLM_API_URL", "https://llm-gateway.acme.example/v1"),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_model=os.environ.get("LLM_MODEL", "acme-chat-medium"),
        policies_dir=os.environ.get("POLICIES_DIR", "policies"),
        log_level=os.environ.get("LOG_LEVEL", "INFO"),
        servicenow_base_url=os.environ.get(
            "SERVICENOW_BASE_URL", "https://acme-hr.service-now.acme.example"
        ),
        servicenow_api_token=os.environ.get("SERVICENOW_API_TOKEN", ""),
    )
