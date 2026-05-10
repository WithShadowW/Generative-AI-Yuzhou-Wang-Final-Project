"""Pydantic schemas for the structured assistant output."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    title: str
    section: Optional[str] = None
    doc_type: Optional[str] = None
    date: Optional[str] = None
    snippet: str = Field(
        default="",
        description="A short verbatim quote (<=30 words) from the source supporting the answer.",
    )


class AssistantAnswer(BaseModel):
    """Strict JSON shape returned by the LLM for every user query."""

    answer: str = Field(
        description="Direct natural-language answer in the user's language. <=120 words."
    )
    sources: List[SourceCitation] = Field(
        default_factory=list,
        description="Cited source documents. Empty for baseline (no-RAG) mode.",
    )
    next_steps: List[str] = Field(
        default_factory=list,
        description="Concrete next actions the employee can take (forms, links, contacts).",
    )
    escalation: Optional[str] = Field(
        default=None,
        description="Who to contact for follow-up. Always populated for sensitive/refused questions.",
    )
    refused: bool = Field(
        default=False,
        description="True when the assistant declined to answer (sensitive topic or out-of-scope).",
    )
