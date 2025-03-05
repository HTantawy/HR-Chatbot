from peoplebot.bot import PeopleBot


class FakeLLM:
    def __init__(self, answer: str = "You get 25 days.") -> None:
        self.answer = answer
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.answer


def make_bot(tmp_path, llm):
    (tmp_path / "annual-leave.md").write_text("# Annual leave\n25 days per year.")
    return PeopleBot(llm, tmp_path)


def test_leave_question_is_answered_from_the_leave_policy(tmp_path):
    llm = FakeLLM()
    result = make_bot(tmp_path, llm).reply("EMP-000123", "How much annual leave do I get?")
    assert result == {"reply": "You get 25 days.", "intent": "leave"}
    assert "25 days per year." in llm.calls[0][1]


def test_out_of_scope_questions_do_not_call_the_llm(tmp_path):
    llm = FakeLLM()
    result = make_bot(tmp_path, llm).reply("EMP-000123", "What's the wifi password?")
    assert result["intent"] == "other"
    assert llm.calls == []
