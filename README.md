# PeopleBot

PeopleBot is Acme's internal HR assistant. Employees ask it questions about HR policies (annual
leave, expenses, benefits) from the intranet chat widget.

> **Fictional sample project.** Acme Ltd, its HR policies, people, systems and data are invented.
> This repository exists as the codebase that the Engineering Knowledge Continuity Agent (EKCA)
> documents in its demo. It is not a real product and contains no real personal data.

## How it works
1. The intranet gateway authenticates the employee (SSO) and calls `POST /chat` with the
   `X-Employee-Id` header.
2. `bot.py` classifies the message into an intent (`intents.py`).
3. For a policy question it loads the matching policy from `policies/` and asks the LLM, through
   Acme's internal LLM gateway (`llm_client.py`), to answer from that policy only.
4. For "how many days do I have left?" it asks the HR system instead (`hris_client.py`); the LLM
   is not involved, so the number is always exact.

## HR system (leave balances)
- `GET {HRIS_BASE_URL}/v1/employees/{id}/leave-balance` with the `HRIS_API_TOKEN` service token.
  The id is the authenticated caller, so employees only ever see their own balance.
- Timeout 5 s. Timeouts and 5xx are retried, up to 3 attempts in total (waits of 0.5 s and 1 s).
  4xx are never retried. A 404 means no leave record (contractors).
- Balances are cached in memory for 15 minutes per employee (`HRIS_CACHE_TTL_S`): the HR system
  allows 100 requests/min per client and balances only change after the nightly approval sync.

## Run locally
```bash
pip install -e ".[dev]"
export LLM_API_URL=https://llm-gateway.acme.example/v1 LLM_API_KEY=...
uvicorn peoplebot.api:app --reload
pytest
```

## Configuration
| Variable | Default | Purpose |
| --- | --- | --- |
| `LLM_API_URL` | `https://llm-gateway.acme.example/v1` | Acme LLM gateway (OpenAI-compatible) |
| `LLM_API_KEY` | (none) | Gateway key, from the secret store |
| `LLM_MODEL` | `acme-chat-medium` | Chat model |
| `POLICIES_DIR` | `policies` | Folder with the policy documents |
| `LOG_LEVEL` | `INFO` | Python log level |
| `HRIS_BASE_URL` | `https://hris.acme.example` | HR system API |
| `HRIS_API_TOKEN` | (none) | HR system service token, from the secret store |
| `HRIS_TIMEOUT_S` | `5` | Timeout per HR system request |
| `HRIS_CACHE_TTL_S` | `900` | How long a leave balance is cached |
