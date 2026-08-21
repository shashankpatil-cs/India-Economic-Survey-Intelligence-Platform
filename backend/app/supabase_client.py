from functools import lru_cache
from supabase import create_client, Client, ClientOptions
from app.config import settings


@lru_cache(maxsize=1)
def get_supabase() -> Client:
    if not settings.supabase_url or not settings.supabase_service_key:
        raise RuntimeError(
            "SUPABASE_URL or SUPABASE_SERVICE_KEY is missing. "
            "Please configure your Supabase credentials in backend/.env"
        )
    opts = ClientOptions(postgrest_client_timeout=60)
    return create_client(settings.supabase_url, settings.supabase_service_key, options=opts)
