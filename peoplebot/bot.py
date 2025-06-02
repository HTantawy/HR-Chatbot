"""Conversation flow: escalate sensitive topics, classify the message, load the policy, ask the LLM."""

import logging
from pathlib import Path

from peoplebot.escalation import detect_sensitive_topic
from peoplebot.intents import classify
from peoplebot.prompts import (
    ESCALATION_FALLBACK_REPLY,
    ESCALATION_REPLY,
    OUT_OF_SCOPE_REPLY,
    SYSTEM_PROMPT,
)
from peoplebot.servicenow_client import TicketError

logger = logging.getLogger("peoplebot")

POLICY_FILES = {
    "leave": "annual-leave.md",
    "expenses": "expenses.md",
    "benefits": "benefits.md",
}


class PeopleBot:
    def __init__(self, llm, policies_dir: str | Path, tickets=None) -> None:
        self._llm = llm
        self._policies_dir = Path(policies_dir)
        self._tickets = tickets

    def reply(self, employee_id: str, message: str) -> dict:
        # Sensitive topics are checked before anything else: these messages never reach the LLM.
        topic = detect_sensitive_topic(message)
        if topic is not None:
            return self._escalate(employee_id, topic)

        intent = classify(message)
        logger.info("chat employee=%s intent=%s message=%r", employee_id, intent, message)
        if intent == "other":
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent}
        policy = (self._policies_dir / POLICY_FILES[intent]).read_text(encoding="utf-8")
        answer = self._llm.complete(SYSTEM_PROMPT, f"POLICY:\n{policy}\n\nQUESTION:\n{message}")
        return {"reply": answer, "intent": intent}

    def _escalate(self, employee_id: str, topic: str) -> dict:
        logger.info("escalation topic=%s", topic)  # no message text: it is sensitive by definition
        try:
            if self._tickets is None:
                raise TicketError("ticketing not configured")
            case_number = self._tickets.create_hr_case(employee_id, topic)
        except TicketError:
            # Even if ServiceNow is down we never fall back to answering with the LLM.
            logger.warning("escalation_ticket_failed topic=%s", topic)
            return {"reply": ESCALATION_FALLBACK_REPLY, "intent": f"escalation:{topic}"}
        return {
            "reply": ESCALATION_REPLY.format(case_number=case_number),
            "intent": f"escalation:{topic}",
        }
