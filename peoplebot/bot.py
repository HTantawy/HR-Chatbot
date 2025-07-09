"""Conversation flow: classify the message, then answer from the HR system or from a policy."""

import logging
from pathlib import Path

from peoplebot.hris_client import EmployeeNotFound, HRISUnavailable
from peoplebot.intents import classify
from peoplebot.prompts import (
    HRIS_UNAVAILABLE_REPLY,
    LEAVE_BALANCE_REPLY,
    NO_LEAVE_RECORD_REPLY,
    OUT_OF_SCOPE_REPLY,
    SYSTEM_PROMPT,
)

logger = logging.getLogger("peoplebot")

POLICY_FILES = {
    "leave": "annual-leave.md",
    "expenses": "expenses.md",
    "benefits": "benefits.md",
}


class PeopleBot:
    def __init__(self, llm, policies_dir: str | Path, hris=None) -> None:
        self._llm = llm
        self._policies_dir = Path(policies_dir)
        self._hris = hris

    def reply(self, employee_id: str, message: str) -> dict:
        intent = classify(message)
        logger.info("chat employee=%s intent=%s message=%r", employee_id, intent, message)
        if intent == "leave_balance":
            return self._leave_balance(employee_id)
        if intent == "other":
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent}
        policy = (self._policies_dir / POLICY_FILES[intent]).read_text(encoding="utf-8")
        answer = self._llm.complete(SYSTEM_PROMPT, f"POLICY:\n{policy}\n\nQUESTION:\n{message}")
        return {"reply": answer, "intent": intent}

    def _leave_balance(self, employee_id: str) -> dict:
        # employee_id is the authenticated caller (X-Employee-Id): employees can only see their
        # own balance.
        try:
            balance = self._hris.get_leave_balance(employee_id)
        except EmployeeNotFound:
            return {"reply": NO_LEAVE_RECORD_REPLY, "intent": "leave_balance"}
        except HRISUnavailable:
            logger.warning("hris_unavailable")
            return {"reply": HRIS_UNAVAILABLE_REPLY, "intent": "leave_balance"}
        reply = LEAVE_BALANCE_REPLY.format(days=balance.remaining_days, as_of=balance.as_of)
        return {"reply": reply, "intent": "leave_balance"}
