from sqlalchemy import Column, Text, ForeignKey, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.models import Base


class ChatSession(Base):
    """A named research session belonging to a user."""
    __tablename__ = "chat_sessions"

    id         = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    user_id    = Column(UUID(as_uuid=True), ForeignKey("auth.users.id", ondelete="CASCADE"), nullable=False)
    title      = Column(Text, nullable=False, default="New Research Session")
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())

    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    """A single message (user or assistant) within a chat session."""
    __tablename__ = "chat_messages"

    id         = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    role       = Column(Text, nullable=False)          # 'user' | 'assistant'
    content    = Column(Text, nullable=False)
    sources    = Column(JSONB, default=list)           # [{year, chapter, section, page, score}]
    chart_data = Column(JSONB, nullable=True)          # Recharts-compatible data or null
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())

    session = relationship("ChatSession", back_populates="messages")
