from sqlalchemy import Column, BigInteger, Text, Integer, Boolean, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.models import Base


class SurveyChunk(Base):
    """A single text chunk from an Economic Survey PDF, with 1024-dim BGE-M3 embedding."""
    __tablename__ = "survey_chunks"

    id            = Column(BigInteger, primary_key=True, autoincrement=True)
    survey_id     = Column(BigInteger, ForeignKey("surveys.id", ondelete="CASCADE"), nullable=False)
    year          = Column(Text, nullable=False)      # denormalized for fast filtering
    page_number   = Column(Integer, nullable=False)
    chapter_title = Column(Text)
    section_title = Column(Text)
    chunk_index   = Column(Integer, nullable=False)
    text          = Column(Text, nullable=False)
    # embedding stored as TEXT in SQLAlchemy (pgvector type handled by Supabase RPC)
    is_table      = Column(Boolean, default=False)
    created_at    = Column(TIMESTAMP(timezone=True), server_default=func.now())

    survey = relationship("Survey", back_populates="chunks")
