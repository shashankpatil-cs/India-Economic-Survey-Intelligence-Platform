"""India Economic Survey Intelligence Platform — FastAPI Application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    auth_router,
    admin_router,
    chat_router,
    reports_router,
    indicators_router,
)

app = FastAPI(
    title="India Economic Survey Intelligence API",
    description="Full-stack AI Platform with BGE-M3 Embeddings, Supabase pgvector, and Claude Tool-Calling Agent",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register modular routers
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(chat_router)
app.include_router(reports_router)
app.include_router(indicators_router)


@app.get("/")
def root():
    return {
        "platform": "India Economic Survey Intelligence Platform",
        "version": "3.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "supabase",
        "embeddings": "BAAI/bge-m3",
    }
