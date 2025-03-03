"""Client for Acme's internal LLM gateway (OpenAI-compatible chat completions API)."""

import httpx

from peoplebot.config import Settings


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, settings: Settings, http: httpx.Client | None = None) -> None:
        self._settings = settings
        self._http = http or httpx.Client(base_url=settings.llm_api_url, timeout=30.0)

    def complete(self, system: str, user: str) -> str:
        response = self._http.post(
            "/chat/completions",
            headers={"Authorization": f"Bearer {self._settings.llm_api_key}"},
            json={
                "model": self._settings.llm_model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0.2,
            },
        )
        if response.status_code != 200:
            raise LLMError(f"LLM gateway returned {response.status_code}")
        return response.json()["choices"][0]["message"]["content"]
