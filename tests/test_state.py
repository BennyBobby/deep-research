import pytest
from pydantic import ValidationError

from deepresearch.state import Critique, Note, NoteCheck, Plan, Verification


def make_note(**overrides: object) -> Note:
    data: dict[str, object] = {
        "claim": "Water boils at 100 C at sea level.",
        "source_url": "https://example.com/boiling",
        "excerpt": "Water boils at 100 degrees Celsius at sea level.",
        "sub_question": "At what temperature does water boil?",
    }
    data.update(overrides)
    return Note.model_validate(data)


def test_note_valid() -> None:
    note = make_note()
    assert str(note.source_url) == "https://example.com/boiling"


def test_note_rejects_invalid_url() -> None:
    with pytest.raises(ValidationError):
        make_note(source_url="not a url")


def test_note_rejects_empty_claim() -> None:
    with pytest.raises(ValidationError):
        make_note(claim="")


def test_note_rejects_long_excerpt() -> None:
    with pytest.raises(ValidationError):
        make_note(excerpt="x" * 501)


@pytest.mark.parametrize("count", [3, 4, 5])
def test_plan_accepts_3_to_5(count: int) -> None:
    assert len(Plan(sub_questions=[f"q{i}" for i in range(count)]).sub_questions) == count


@pytest.mark.parametrize("count", [0, 2, 6])
def test_plan_rejects_other_sizes(count: int) -> None:
    with pytest.raises(ValidationError):
        Plan(sub_questions=[f"q{i}" for i in range(count)])


def test_note_check_rejects_negative_index() -> None:
    with pytest.raises(ValidationError):
        NoteCheck(note_index=-1, supported=True, reason="ok")


def test_verification_gaps_default_to_empty() -> None:
    v = Verification(checks=[NoteCheck(note_index=0, supported=True, reason="ok")])
    assert v.gaps == []


def test_critique_approved_needs_no_issue() -> None:
    assert Critique(approved=True).issues == []


def test_critique_rejected_requires_an_issue() -> None:
    with pytest.raises(ValidationError):
        Critique(approved=False)
    assert Critique(approved=False, issues=["Section 2 has no citations."]).approved is False
