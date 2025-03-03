"""Conversation flow: classify the message, load the matching policy, ask the LLM."""

import logging
from pathlib import Path

from peoplebot.intents import classify
from peoplebot.prompts import OUT_OF_SCOPE_REPLY, SYSTEM_PROMPT

logger = logging.getLogger("peoplebot")

POLICY_FILES = {
    "leave": "annual-leave.md",
    "expenses": "expenses.md",
    "benefits": "benefits.md",
}


class PeopleBot:
    def __init__(self, llm, policies_dir: str | Path) -> None:
        self._llm = llm
        self._policies_dir = Path(policies_dir)

    def reply(self, employee_id: str, message: str) -> dict:
        intent = classify(message)
        logger.info("chat employee=%s intent=%s message=%r", employee_id, intent, message)
        if intent == "other":
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent}
        policy = (self._policies_dir / POLICY_FILES[intent]).read_text(encoding="utf-8")
        answer = self._llm.complete(SYSTEM_PROMPT, f"POLICY:\n{policy}\n\nQUESTION:\n{message}")
        return {"reply": answer, "intent": intent}
