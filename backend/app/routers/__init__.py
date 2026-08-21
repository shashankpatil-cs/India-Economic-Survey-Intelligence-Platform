"""Routers package."""
from app.routers.auth import router as auth_router
from app.routers.admin import router as admin_router
from app.routers.chat import router as chat_router
from app.routers.reports import router as reports_router
from app.routers.indicators import router as indicators_router

__all__ = [
    "auth_router",
    "admin_router",
    "chat_router",
    "reports_router",
    "indicators_router",
]
