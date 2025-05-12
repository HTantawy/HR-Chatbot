"""Removes personal data from chat messages before they are logged or sent to the LLM.

Each match is replaced by a placeholder such as [EMAIL], so the sentence still reads naturally
for the LLM ("my email is [EMAIL]").

Not redacted on purpose: people's names. A name list produced too many false positives on
ordinary words ("May", "Bill", "Grant") and made answers unreadable. Revisit if the LLM gateway
ever leaves the EU/UK data boundary.
"""

import re

# Order matters: emails first, so the digits inside an email are not matched as a phone number.
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    # UK National Insurance number, e.g. QQ 12 34 56 C. Deliberately broad: no prefix checks.
    ("NI_NUMBER", re.compile(r"\b[A-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b", re.IGNORECASE)),
    ("EMPLOYEE_ID", re.compile(r"\bEMP-?\d{6}\b", re.IGNORECASE)),
    # UK mobile numbers in the formats employees actually type: 07700 900123, 07700900123,
    # +44 7700 900123 and +44 (0)7700 900123.
    ("PHONE", re.compile(r"(?<!\d)(?:\+44\s?7\d{3}|07\d{3})\s?\d{3}\s?\d{3}(?!\d)")),
]


def redact(text: str) -> tuple[str, dict[str, int]]:
    """Return the redacted text and how many matches of each kind were replaced."""
    counts: dict[str, int] = {}
    for label, pattern in PATTERNS:
        text, n = pattern.subn(f"[{label}]", text)
        if n:
            counts[label] = n
    return text, counts
