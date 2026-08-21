from sqlalchemy import Column, Text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.models import Base


class UserProfile(Base):
    """Extended profile for Supabase Auth users, storing role (admin | user)."""
    __tablename__ = "user_profiles"

    id         = Column(UUID(as_uuid=True), primary_key=True)  # matches auth.users.id
    email      = Column(Text, nullable=False)
    role       = Column(Text, default="user", nullable=False)   # 'admin' | 'user'
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
