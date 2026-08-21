from datetime import datetime
from pydantic import BaseModel


class SurveyOut(BaseModel):
    id: int
    year: str
    title: str
    volume: str | None = None
    storage_path: str | None = None
    total_pages: int | None = None
    num_chunks: int = 0
    status: str
    created_at: datetime | str

    class Config:
        from_attributes = True
