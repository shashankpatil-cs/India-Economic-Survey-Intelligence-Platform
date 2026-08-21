from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    supabase_url: str = ""
    supabase_service_key: str = ""

    embedding_model: str = "BAAI/bge-m3"   # 1024-dim, free, offline

    # Generation backend: "local" (free, offline, flan-t5) or "claude" (better
    # quality, needs an Anthropic API key + network + usage cost).
    generation_backend: str = "local"
    generation_model: str = "google/flan-t5-base"

    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-4-6"

    top_k: int = 3          # keep low to save Claude API tokens
    chunk_size: int = 700
    chunk_overlap: int = 100

    class Config:
        env_file = ".env"


settings = Settings()
