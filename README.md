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
3. For a policy question it retrieves the most relevant policy excerpts (`retrieval.py`) and asks
   the LLM, through Acme's internal LLM gateway (`llm_client.py`), to answer from them only.

## How answers are grounded
- Policies in `policies/` are split into chunks at headings (max 500 characters) and embedded
  when the app starts. The index lives in memory and is rebuilt on every restart.
- For each question the 3 most similar chunks with similarity >= 0.75 are sent to the LLM, and
  their sources (`annual-leave.md#carry-over`) are returned as citations.
- If no chunk reaches 0.75, PeopleBot says it does not know and does not call the LLM.
- To add a policy, drop a Markdown file into `policies/` and restart.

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
| `EMBEDDING_MODEL` | `acme-embed-small` | Embedding model for retrieval |
| `POLICIES_DIR` | `policies` | Folder with the policy documents |
| `RETRIEVAL_TOP_K` | `3` | Excerpts sent to the LLM |
| `RETRIEVAL_MIN_SIMILARITY` | `0.75` | Minimum cosine similarity; below it PeopleBot does not answer |
| `LOG_LEVEL` | `INFO` | Python log level |
