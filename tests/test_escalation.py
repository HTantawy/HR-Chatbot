import pytest

from peoplebot.bot import PeopleBot
from peoplebot.escalation import detect_sensitive_topic
from peoplebot.servicenow_client import TicketError


@pytest.mark.parametrize(
    "message, topic",
    [
        ("I want to raise a grievance", "grievance"),
        ("I'm being bullied by a colleague", "harassment"),
        ("How long is my notice period if I resign?", "resignation"),
        ("Who do I tell about a medical condition?", "medical"),
        ("How much annual leave do I get?", None),
    ],
)
def test_detects_sensitive_topics(message, topic):
    assert detect_sensitive_topic(message) == topic


class FakeLLM:
    def __init__(self) -> None:
        self.calls = []

    def complete(self, system, user):
        self.calls.append((system, user))
        return "ok"


class FakeTickets:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.cases = []

    def create_hr_case(self, employee_id, topic):
        if self.fail:
            raise TicketError("down")
        self.cases.append((employee_id, topic))
        return "HRC0012345"


def test_sensitive_message_opens_a_case_and_skips_the_llm(tmp_path):
    llm, tickets = FakeLLM(), FakeTickets()
    result = PeopleBot(llm, tmp_path, tickets).reply("EMP-000123", "I want to resign")
    assert "HRC0012345" in result["reply"]
    assert result["intent"] == "escalation:resignation"
    assert tickets.cases == [("EMP-000123", "resignation")]
    assert llm.calls == []


def test_servicenow_down_still_never_uses_the_llm(tmp_path):
    llm = FakeLLM()
    result = PeopleBot(llm, tmp_path, FakeTickets(fail=True)).reply("EMP-000123", "I was harassed")
    assert "hr-advisors@acme.example" in result["reply"]
    assert llm.calls == []
