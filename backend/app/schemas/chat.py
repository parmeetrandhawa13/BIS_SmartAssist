from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class Confidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    NO_EVIDENCE = "NO_EVIDENCE"


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=800)
    language: str | None = Field(default=None, pattern="^(en|hi)$")
    session_id: str | None = Field(default=None, max_length=80)


class StandardSearchRequest(BaseModel):
    product_name: str | None = Field(default=None, max_length=160)
    product_description: str = Field(min_length=1, max_length=800)
    material: str | None = Field(default=None, max_length=160)
    application: str | None = Field(default=None, max_length=160)
    intended_use: str | None = Field(default=None, max_length=160)
    language: str | None = Field(default="en", pattern="^(en|hi)$")


class SourceCard(BaseModel):
    id: str
    source: str
    source_type: str
    standard: str | None = None
    standard_number: str | None = None
    title: str
    relevance: str
    source_url: str | None = None
    url: str | None = None
    last_verified: str


class ChatResponse(BaseModel):
    answer: str
    intent: str
    language: str
    confidence: Confidence
    needs_clarification: bool = False
    clarifying_question: str | None = None
    sources: list[SourceCard] = []
    disclaimer: str
    metadata: dict[str, Any] = {}


class FeedbackRequest(BaseModel):
    query: str = Field(min_length=1, max_length=800)
    helpful: bool
    comment: str | None = Field(default=None, max_length=1000)
