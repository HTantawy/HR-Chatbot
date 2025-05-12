"""Conversation flow: redact personal data, classify the message, load the policy, ask the LLM."""

import logging
from pathlib import Path

from peoplebot.intents import classify
from peoplebot.prompts import OUT_OF_SCOPE_REPLY, SYSTEM_PROMPT
from peoplebot.redaction import redact

logger = logging.getLogger("peoplebot")

POLICY_FILES = {
    "leave": "annual-leave.md",
    "expenses": "expenses.md",
    "benefits": "benefits.md",
}


class PeopleBot:
    def __init__(self, llm, policies_dir: str | Path, redaction_enabled: bool = True) -> None:
        self._llm = llm
        self._policies_dir = Path(policies_dir)
        self._redaction_enabled = redaction_enabled

    def reply(self, employee_id: str, message: str) -> dict:
        # Redact FIRST: nothing below this line (logs, intent detection, LLM) sees personal data.
        # The employee id used for lookups comes from the authenticated X-Employee-Id header,
        # never from the message text, so redacting ids in the text is safe.
        if self._redaction_enabled:
            message, redactions = redact(message)
        else:
            redactions = {}
        intent = classify(message)
        # Never log the message text, only what kind of request it was.
        logger.info("chat intent=%s redactions=%s", intent, redactions)
        if intent == "other":
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent}
        policy = (self._policies_dir / POLICY_FILES[intent]).read_text(encoding="utf-8")
        answer = self._llm.complete(SYSTEM_PROMPT, f"POLICY:\n{policy}\n\nQUESTION:\n{message}")
        return {"reply": answer, "intent": intent}
