from sqlalchemy import Column, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.sql import func

from app.models import Base


class SavedReport(Base):
    """A research report saved by a user for future reference."""
    __tablename__ = "saved_reports"

    id            = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    user_id       = Column(UUID(as_uuid=True), ForeignKey("auth.users.id", ondelete="CASCADE"), nullable=False)
    title         = Column(Text, nullable=False)
    summary       = Column(Text)
    content       = Column(Text, nullable=False)            # Full markdown content
    year_coverage = Column(ARRAY(Text))                     # e.g. ['2022-23', '2023-24']
    created_at    = Column(TIMESTAMP(timezone=True), server_default=func.now())
