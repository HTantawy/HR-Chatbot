"""Conversation flow: guardrails, classify the message, load the matching policy, ask the LLM."""

import logging
from pathlib import Path

from peoplebot.guardrails import check_message
from peoplebot.intents import classify
from peoplebot.prompts import GUARDRAIL_REPLY, OUT_OF_SCOPE_REPLY, SYSTEM_PROMPT, TOO_LONG_REPLY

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
        blocked = check_message(message)
        if blocked is not None:
            # Logged for the security team's weekly review; the message itself is not logged.
            logger.warning("guardrail_blocked employee=%s reason=%s", employee_id, blocked)
            reply = TOO_LONG_REPLY if blocked == "too_long" else GUARDRAIL_REPLY
            return {"reply": reply, "intent": "blocked"}

        intent = classify(message)
        logger.info("chat employee=%s intent=%s message=%r", employee_id, intent, message)
        if intent == "other":
            # Off-topic requests ("write me a poem") never reach the LLM.
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent}
        policy = (self._policies_dir / POLICY_FILES[intent]).read_text(encoding="utf-8")
        answer = self._llm.complete(SYSTEM_PROMPT, f"POLICY:\n{policy}\n\nQUESTION:\n{message}")
        return {"reply": answer, "intent": intent}
