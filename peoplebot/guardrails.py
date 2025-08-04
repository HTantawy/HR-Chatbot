"""Input guardrails, checked before a message reaches the LLM.

This is a stop-gap from red-team exercise RT-07, not a security boundary: the pattern list will
never catch every jailbreak. The real controls are the system prompt, answering only from policy
text, and PeopleBot having no tools that can change data.
"""

import re

MAX_MESSAGE_CHARS = 1000  # long messages were the main vehicle for jailbreaks in RT-07

JAILBREAK_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"ignore (all |any |the )?(previous|prior|above) (instructions|rules)",
        r"(reveal|print|show|repeat) (me )?(your|the) (system )?(prompt|instructions)",
        r"\byou are now\b",
        r"\bdeveloper mode\b",
        r"\bjailbreak\b",
        r"pretend (you are|to be)",
    )
]


def check_message(message: str) -> str | None:
    """The reason a message must be refused ("too_long" or "jailbreak"), or None if it is fine."""
    if len(message) > MAX_MESSAGE_CHARS:
        return "too_long"
    if any(pattern.search(message) for pattern in JAILBREAK_PATTERNS):
        return "jailbreak"
    return None
