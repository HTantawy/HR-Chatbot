"""HTTP API. The intranet chat widget calls POST /chat through the SSO gateway."""

import logging
from functools import lru_cache

from fastapi import Depends, FastAPI, Header
from pydantic import BaseModel, Field

from peoplebot.bot import PeopleBot
from peoplebot.config import load_settings
from peoplebot.llm_client import LLMClient
from peoplebot.retrieval import PolicyIndex


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str
    intent: str
    sources: list[str]


@lru_cache
def get_bot() -> PeopleBot:
    settings = load_settings()
    logging.basicConfig(level=settings.log_level)
    llm = LLMClient(settings)
    index = PolicyIndex(
        llm.embed,
        top_k=settings.retrieval_top_k,
        min_similarity=settings.retrieval_min_similarity,
    )
    # Built once per process, on the first request after a deploy or restart.
    index.add_directory(settings.policies_dir)
    return PeopleBot(llm, index)


def current_employee(x_employee_id: str = Header()) -> str:
    # The SSO gateway authenticates the employee and sets this header; requests that bypass the
    # gateway are blocked at the network level.
    return x_employee_id


app = FastAPI(title="PeopleBot")


@app.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    employee_id: str = Depends(current_employee),
    bot: PeopleBot = Depends(get_bot),
) -> ChatResponse:
    return ChatResponse(**bot.reply(employee_id, body.message))
