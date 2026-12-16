"""State and Pydantic schemas shared by the agents."""

import operator
from typing import Annotated, Self, TypedDict

from pydantic import BaseModel, Field, HttpUrl, model_validator


class Note(BaseModel):
    """One sourced claim produced by a researcher."""

    claim: str = Field(min_length=1, description="A single factual statement.")
    source_url: HttpUrl = Field(description="URL of the page that supports the claim.")
    excerpt: str = Field(
        min_length=1,
        max_length=500,
        description="Short verbatim quote from the source that supports the claim.",
    )
    sub_question: str = Field(description="The sub-question this note helps answer.")


class Plan(BaseModel):
    """The planner's output: independent sub-questions to research in parallel."""

    sub_questions: list[str] = Field(
        min_length=3,
        max_length=5,
        description="3 to 5 independent, self-contained research sub-questions.",
    )


class NoteCheck(BaseModel):
    """The verifier's judgement on one note."""

    note_index: int = Field(ge=0, description="Index of the note in the list that was checked.")
    supported: bool = Field(description="True only if the excerpt really supports the claim.")
    reason: str = Field(description="One short sentence explaining the judgement.")


class Verification(BaseModel):
    """The verifier's output: a verdict per note, plus important missing information."""

    checks: list[NoteCheck]
    gaps: list[str] = Field(
        default_factory=list,
        description="Important information still missing. Empty if the notes are sufficient.",
    )


class Critique(BaseModel):
    """The critic's review of the report."""

    approved: bool = Field(description="True if the report can be published as is.")
    issues: list[str] = Field(
        default_factory=list,
        description="Concrete problems to fix: missing parts, contradictions, uncited claims.",
    )

    @model_validator(mode="after")
    def _issues_required_when_rejected(self) -> Self:
        if not self.approved and not self.issues:
            raise ValueError("A rejected report must list at least one issue.")
        return self


class ResearchState(TypedDict, total=False):
    """Shared state of the research graph. Nodes return only the keys they update."""

    question: str
    sub_questions: list[str]
    notes: Annotated[list[Note], operator.add]
    verified_notes: list[Note]
    gaps: list[str]
    iteration: int
    report: str
    revision: int
