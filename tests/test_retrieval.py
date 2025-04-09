from peoplebot.retrieval import PolicyIndex, chunk_markdown, cosine

POLICY = """# Annual leave
## Entitlement
25 days per year.
## Carry-over
Up to 5 days, used by 31 March.
"""


def test_chunks_follow_headings_and_carry_a_citation():
    chunks = chunk_markdown("annual-leave.md", POLICY)
    assert [c.source for c in chunks] == [
        "annual-leave.md#entitlement",
        "annual-leave.md#carry-over",
    ]


def test_long_sections_are_split():
    chunks = chunk_markdown("long.md", "# A\n" + "x" * 1200, max_chars=500)
    assert [len(c.text) for c in chunks] == [500, 500, 200]


def test_cosine():
    assert cosine([1, 0], [1, 0]) == 1.0
    assert cosine([1, 0], [0, 1]) == 0.0


def fake_embed(texts):
    # 3-d "embeddings": one axis per topic, so similarity is 1.0 within a topic and 0.0 across.
    def vector(text):
        if "days" in text or "leave" in text:
            return [1.0, 0.0, 0.0]
        if "£" in text or "meal" in text.lower():
            return [0.0, 1.0, 0.0]
        return [0.0, 0.0, 1.0]

    return [vector(t) for t in texts]


def test_search_drops_matches_below_the_threshold(tmp_path):
    (tmp_path / "annual-leave.md").write_text(POLICY)
    (tmp_path / "expenses.md").write_text("# Expenses\n## Meals\nUp to £30 per day.\n")
    index = PolicyIndex(fake_embed, top_k=3, min_similarity=0.75)
    assert index.add_directory(tmp_path) == 3
    sources = [m.chunk.source for m in index.search("How many leave days?")]
    assert "expenses.md#meals" not in sources
    assert index.search("Something unrelated") == []
