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

## Privacy
- `redaction.py` replaces emails, National Insurance numbers, employee ids and UK mobile numbers
  with placeholders (`[EMAIL]`, ...) **before** anything else happens: logs, intent detection and
  the LLM never see them.
- Logs contain the intent and redaction counts only, never the message text.
- Names are not redacted (too many false positives on ordinary words).
- `REDACTION_ENABLED=false` is for local debugging only.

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
| `REDACTION_ENABLED` | `true` | Must stay `true` outside local debugging |
