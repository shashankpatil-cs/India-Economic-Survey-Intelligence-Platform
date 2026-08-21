from sqlalchemy import Column, BigInteger, Text, Integer, String, TIMESTAMP, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.models import Base


class Survey(Base):
    """One Economic Survey document (a single PDF upload)."""
    __tablename__ = "surveys"

    id           = Column(BigInteger, primary_key=True, autoincrement=True)
    year         = Column(Text, nullable=False)       # e.g. '2023-24'
    title        = Column(Text, nullable=False)
    volume       = Column(Text)
    storage_path = Column(Text)
    total_pages  = Column(Integer)
    num_chunks   = Column(Integer, default=0)
    status       = Column(
        Text,
        default="processing",
        nullable=False,
    )
    created_at   = Column(TIMESTAMP(timezone=True), server_default=func.now())

    chunks = relationship("SurveyChunk", back_populates="survey", cascade="all, delete-orphan")
