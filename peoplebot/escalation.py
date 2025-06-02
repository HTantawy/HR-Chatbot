"""Detects sensitive topics that PeopleBot must never answer itself.

Agreed with Employee Relations: grievances, harassment, resignations and medical matters always go
to a human HR advisor, even when a policy document covers them. Matching is deliberately broad: a
false positive costs an advisor a few minutes, a false negative can hurt someone.
"""

SENSITIVE_TOPICS: dict[str, tuple[str, ...]] = {
    "grievance": ("grievance", "complaint about my manager", "unfair treatment", "discriminat"),
    "harassment": ("harass", "bully", "bullied", "inappropriate behaviour", "unwanted"),
    "resignation": ("resign", "quit my job", "notice period", "leaving acme", "hand in my notice"),
    "medical": ("medical", "diagnos", "mental health", "pregnan", "disability", "sick note"),
}


def detect_sensitive_topic(message: str) -> str | None:
    """The first sensitive topic mentioned in the message, or None."""
    text = message.lower()
    for topic, keywords in SENSITIVE_TOPICS.items():
        if any(keyword in text for keyword in keywords):
            return topic
    return None
