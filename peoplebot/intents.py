"""Keyword-based intent detection: cheap, fast and predictable, good enough for the first release."""

INTENT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "leave": ("annual leave", "holiday", "vacation", "time off", "day off", "days off"),
    "expenses": ("expense", "receipt", "claim", "mileage", "reimburse"),
    "benefits": ("pension", "health insurance", "benefit", "cycle to work"),
}


def classify(message: str) -> str:
    """Return the first intent whose keywords appear in the message, or "other"."""
    text = message.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return intent
    return "other"
