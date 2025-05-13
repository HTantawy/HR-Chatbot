# All personal data below is fake: example.com addresses, QQ-prefixed NI numbers (the prefix HMRC
# uses for examples) and made-up employee ids.
import logging

from peoplebot.bot import PeopleBot
from peoplebot.redaction import redact


def test_redacts_each_kind_of_personal_data():
    text, counts = redact(
        "I'm EMP-000123, email jane.doe@example.com, NI QQ 12 34 56 C, mobile 07700 900123."
    )
    assert text == "I'm [EMPLOYEE_ID], email [EMAIL], NI [NI_NUMBER], mobile [PHONE]."
    assert counts == {"EMAIL": 1, "NI_NUMBER": 1, "EMPLOYEE_ID": 1, "PHONE": 1}


def test_names_are_not_redacted():
    text, counts = redact("Can Jane Doe book leave in May?")
    assert text == "Can Jane Doe book leave in May?"
    assert counts == {}


class FakeLLM:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return "ok"


def test_llm_and_logs_never_see_personal_data(tmp_path, caplog):
    (tmp_path / "expenses.md").write_text("# Expenses\nReceipts over £25.")
    llm = FakeLLM()
    with caplog.at_level(logging.INFO, logger="peoplebot"):
        PeopleBot(llm, tmp_path).reply("EMP-000123", "Send my expense claim to jane@example.com")
    assert "jane@example.com" not in llm.calls[0][1]
    assert "[EMAIL]" in llm.calls[0][1]
    assert "jane@example.com" not in caplog.text
    assert "redactions={'EMAIL': 1}" in caplog.text
