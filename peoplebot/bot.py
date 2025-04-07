"""Conversation flow: classify the message, retrieve the relevant policy excerpts, ask the LLM."""

import logging

from peoplebot.intents import classify
from peoplebot.prompts import NOT_FOUND_REPLY, OUT_OF_SCOPE_REPLY, SYSTEM_PROMPT
from peoplebot.retrieval import PolicyIndex

logger = logging.getLogger("peoplebot")


class PeopleBot:
    def __init__(self, llm, index: PolicyIndex) -> None:
        self._llm = llm
        self._index = index

    def reply(self, employee_id: str, message: str) -> dict:
        intent = classify(message)
        logger.info("chat employee=%s intent=%s message=%r", employee_id, intent, message)
        if intent == "other":
            return {"reply": OUT_OF_SCOPE_REPLY, "intent": intent, "sources": []}

        matches = self._index.search(message)
        if not matches:
            # Nothing similar enough: answering would mean guessing.
            return {"reply": NOT_FOUND_REPLY, "intent": intent, "sources": []}

        excerpts = "\n\n".join(f"[{m.chunk.source}]\n{m.chunk.text}" for m in matches)
        answer = self._llm.complete(SYSTEM_PROMPT, f"EXCERPTS:\n{excerpts}\n\nQUESTION:\n{message}")
        sources = list(dict.fromkeys(m.chunk.source for m in matches))
        return {"reply": answer, "intent": intent, "sources": sources}
