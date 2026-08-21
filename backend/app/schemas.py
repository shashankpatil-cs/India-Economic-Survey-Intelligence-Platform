from datetime import datetime
from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str | None = None
    num_chunks: int = 0
    storage_path: str | None = None
    created_at: datetime | str

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    question: str
    top_k: int | None = None


class SourceChunk(BaseModel):
    document_id: int
    filename: str
    chunk_index: int
    text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
