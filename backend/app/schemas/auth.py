from datetime import datetime
from pydantic import BaseModel


class UserProfileOut(BaseModel):
    id: str
    email: str
    role: str  # 'admin' | 'user'
    created_at: datetime | str


class CurrentUser(BaseModel):
    """Decoded JWT claim + role from user_profiles."""
    id: str         # UUID string
    email: str
    role: str       # 'admin' | 'user'
