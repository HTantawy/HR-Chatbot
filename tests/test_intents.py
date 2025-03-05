import pytest

from peoplebot.intents import classify


@pytest.mark.parametrize(
    "message, intent",
    [
        ("How much annual leave do I get?", "leave"),
        ("Do I need a receipt for a taxi?", "expenses"),
        ("How does the pension match work?", "benefits"),
        ("What's the wifi password?", "other"),
    ],
)
def test_classify(message, intent):
    assert classify(message) == intent
