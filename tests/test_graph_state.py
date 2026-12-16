from langgraph.graph import END, START, StateGraph

from deepresearch.state import Note, ResearchState


def make_note(claim: str) -> Note:
    return Note.model_validate(
        {
            "claim": claim,
            "source_url": "https://example.com/page",
            "excerpt": "Some supporting text.",
            "sub_question": "A question?",
        }
    )


def test_notes_from_parallel_nodes_are_merged() -> None:
    def worker_a(state: ResearchState) -> dict[str, list[Note]]:
        return {"notes": [make_note("from A")]}

    def worker_b(state: ResearchState) -> dict[str, list[Note]]:
        return {"notes": [make_note("from B")]}

    builder = StateGraph(ResearchState)
    builder.add_node("a", worker_a)
    builder.add_node("b", worker_b)
    builder.add_edge(START, "a")
    builder.add_edge(START, "b")
    builder.add_edge("a", END)
    builder.add_edge("b", END)
    graph = builder.compile()

    result = graph.invoke({"question": "q", "notes": []})

    assert {n.claim for n in result["notes"]} == {"from A", "from B"}
