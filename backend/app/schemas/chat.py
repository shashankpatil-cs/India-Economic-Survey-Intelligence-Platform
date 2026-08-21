from datetime import datetime
from typing import Any
from pydantic import BaseModel


# --- Citations from RAG retrieval ---
class SourceCitation(BaseModel):
    survey_id: int
    year: str
    page_number: int
    chapter_title: str | None = None
    section_title: str | None = None
    chunk_index: int
    text: str
    score: float  # cosine similarity 0–1


# --- Chat request from user ---
class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None       # UUID string; if None, new session is created
    years: list[str] | None = None      # e.g. ['2023-24', '2022-23'] — None = all years
    top_k: int = 3


# --- Chat response sent back to frontend ---
class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    chart_data: dict[str, Any] | None = None  # Recharts-ready JSON or null
    session_id: str


# --- Session list entry ---
class ChatSessionOut(BaseModel):
    id: str
    title: str
    created_at: datetime | str
    updated_at: datetime | str


# --- Single message in history ---
class ChatMessageOut(BaseModel):
    id: str
    role: str
    content: str
    sources: list[SourceCitation] = []
    chart_data: dict[str, Any] | None = None
    created_at: datetime | str
