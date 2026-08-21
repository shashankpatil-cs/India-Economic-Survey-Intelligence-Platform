from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- Supabase ---
    supabase_url: str = ""
    supabase_service_key: str = ""

    # --- Embeddings (local, free, offline) ---
    embedding_model: str = "BAAI/bge-m3"   # 1024-dim BGE-M3

    # --- Generation Backend ---
    # "claude" = Anthropic API (recommended)
    # "local"  = flan-t5-base (free but low quality)
    generation_backend: str = "claude"
    generation_model: str = "google/flan-t5-base"

    # --- Anthropic Claude ---
    anthropic_api_key: str = ""
    claude_model: str = "claude-haiku-4-5-20251001"   # Cheapest/fastest on free tier

    # --- RAG Retrieval ---
    top_k: int = 3           # Keep low to minimize Claude API token usage
    chunk_size: int = 700
    chunk_overlap: int = 100

    class Config:
        env_file = ".env"
        extra = "ignore"     # Silently ignore GENERATION_MODEL / EMBEDDING_MODEL in env


settings = Settings()
