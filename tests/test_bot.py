from peoplebot.bot import PeopleBot
from peoplebot.retrieval import PolicyIndex


class FakeLLM:
    def __init__(self, answer: str = "You get 25 days.") -> None:
        self.answer = answer
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.answer


def fake_embed(texts):
    return [[1.0, 0.0] if "leave" in t.lower() or "days" in t else [0.0, 1.0] for t in texts]


def make_bot(tmp_path, llm):
    (tmp_path / "annual-leave.md").write_text("# Annual leave\n## Entitlement\n25 days per year.")
    index = PolicyIndex(fake_embed)
    index.add_directory(tmp_path)
    return PeopleBot(llm, index)


def test_leave_question_is_answered_with_citations(tmp_path):
    llm = FakeLLM()
    result = make_bot(tmp_path, llm).reply("EMP-000123", "How much annual leave do I get?")
    assert result["reply"] == "You get 25 days."
    assert result["sources"] == ["annual-leave.md#entitlement"]
    assert "[annual-leave.md#entitlement]" in llm.calls[0][1]


def test_no_relevant_excerpt_means_no_llm_call(tmp_path):
    llm = FakeLLM()
    result = make_bot(tmp_path, llm).reply("EMP-000123", "Can I claim my pension early?")
    assert "couldn't find" in result["reply"]
    assert llm.calls == []


def test_out_of_scope_questions_do_not_call_the_llm(tmp_path):
    llm = FakeLLM()
    result = make_bot(tmp_path, llm).reply("EMP-000123", "What's the wifi password?")
    assert result["intent"] == "other"
    assert llm.calls == []
