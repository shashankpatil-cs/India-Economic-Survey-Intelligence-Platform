"""Supabase Storage Service for Economic Survey PDF archiving."""
import logging
import uuid
from app.supabase_client import get_supabase

logger = logging.getLogger(__name__)

STORAGE_BUCKET = "documents"


def upload_pdf_to_storage(
    filename: str,
    content: bytes,
    year: str,
) -> str | None:
    """
    Uploads the raw survey PDF into Supabase Storage bucket 'documents' under a year-based path.

    Returns:
        Storage path string (e.g. '2023-24/uuid-filename.pdf') or None if upload failed.
    """
    try:
        client = get_supabase()
        clean_name = filename.replace(" ", "_")
        storage_path = f"{year}/{str(uuid.uuid4())[:8]}-{clean_name}"

        try:
            client.storage.from_(STORAGE_BUCKET).upload(
                path=storage_path,
                file=content,
                file_options={"content-type": "application/pdf", "upsert": "true"},
            )
            return storage_path
        except Exception as upload_err:
            # Auto-create bucket if missing
            if "not found" in str(upload_err).lower() or "404" in str(upload_err):
                try:
                    client.storage.create_bucket(STORAGE_BUCKET, options={"public": False})
                    client.storage.from_(STORAGE_BUCKET).upload(
                        path=storage_path,
                        file=content,
                        file_options={"content-type": "application/pdf", "upsert": "true"},
                    )
                    return storage_path
                except Exception as retry_err:
                    logger.warning(f"Auto-creating bucket '{STORAGE_BUCKET}' failed: {retry_err}")
            else:
                logger.warning(f"Storage upload error: {upload_err}")
        return None
    except Exception as e:
        logger.error(f"Failed to access Supabase Storage: {e}")
        return None


def delete_pdf_from_storage(storage_path: str) -> bool:
    """Deletes a file from Supabase Storage."""
    if not storage_path:
        return False
    try:
        client = get_supabase()
        client.storage.from_(STORAGE_BUCKET).remove([storage_path])
        return True
    except Exception as e:
        logger.warning(f"Could not remove '{storage_path}' from storage: {e}")
        return False
