from datetime import datetime
from pydantic import BaseModel


class SavedReportCreate(BaseModel):
    title: str
    summary: str | None = None
    content: str
    year_coverage: list[str] = []


class SavedReportOut(BaseModel):
    id: str
    user_id: str
    title: str
    summary: str | None = None
    content: str
    year_coverage: list[str] = []
    created_at: datetime | str
