import logging
import uuid
from typing import Any
from app.supabase_client import get_supabase

logger = logging.getLogger(__name__)

STORAGE_BUCKET = "documents"


def upload_file_to_storage(filename: str, content: bytes, content_type: str | None = None) -> str | None:
    """Uploads raw file to Supabase Storage bucket 'documents', auto-creating the bucket if needed."""
    try:
        client = get_supabase()
        file_path = f"{uuid.uuid4()}-{filename}"
        try:
            client.storage.from_(STORAGE_BUCKET).upload(
                path=file_path,
                file=content,
                file_options={"content-type": content_type or "application/octet-stream", "upsert": "true"},
            )
            return file_path
        except Exception as upload_err:
            # If bucket doesn't exist yet, attempt to create it automatically
            if "not found" in str(upload_err).lower() or "404" in str(upload_err):
                try:
                    client.storage.create_bucket(STORAGE_BUCKET, options={"public": False})
                    client.storage.from_(STORAGE_BUCKET).upload(
                        path=file_path,
                        file=content,
                        file_options={"content-type": content_type or "application/octet-stream", "upsert": "true"},
                    )
                    return file_path
                except Exception as retry_err:
                    logger.warning(f"Auto-creating bucket '{STORAGE_BUCKET}' or retry failed: {retry_err}")
            else:
                logger.warning(f"Could not upload to Supabase Storage (bucket '{STORAGE_BUCKET}'): {upload_err}")
        return None
    except Exception as e:
        logger.warning(f"Storage error: {e}")
        return None


def insert_document(
    filename: str,
    content_type: str | None,
    num_chunks: int,
    storage_path: str | None = None,
) -> dict[str, Any]:
    """Inserts a new document record into Supabase 'documents' table."""
    client = get_supabase()
    payload = {
        "filename": filename,
        "content_type": content_type,
        "num_chunks": num_chunks,
        "storage_path": storage_path,
    }
    res = client.table("documents").insert(payload).execute()
    if not res.data:
        raise RuntimeError("Failed to insert document into Supabase")
    return res.data[0]


def insert_chunks(
    document_id: int,
    chunks: list[str],
    vectors: list[list[float]],
) -> None:
    """Bulk inserts text chunks and embedding vectors into Supabase 'chunks' table."""
    client = get_supabase()
    rows = [
        {
            "document_id": document_id,
            "chunk_index": i,
            "text": piece,
            "embedding": vec,
        }
        for i, (piece, vec) in enumerate(zip(chunks, vectors))
    ]

    # Batch insert in chunks of 100 to prevent payload size issues
    batch_size = 100
    for i in range(0, len(rows), batch_size):
        batch = rows[i : i + batch_size]
        client.table("chunks").insert(batch).execute()


def list_documents() -> list[dict[str, Any]]:
    """Fetches all documents ordered by creation date descending."""
    client = get_supabase()
    res = client.table("documents").select("*").order("created_at", desc=True).execute()
    return res.data or []


def get_document(document_id: int) -> dict[str, Any] | None:
    """Fetches a single document by ID."""
    client = get_supabase()
    res = client.table("documents").select("*").eq("id", document_id).execute()
    return res.data[0] if res.data else None


def delete_document(document_id: int) -> bool:
    """Deletes a document by ID. Chunks are deleted automatically via CASCADE."""
    client = get_supabase()
    doc = get_document(document_id)
    if not doc:
        return False

    # Clean up storage if storage_path was recorded
    if doc.get("storage_path"):
        try:
            client.storage.from_(STORAGE_BUCKET).remove([doc["storage_path"]])
        except Exception as e:
            logger.warning(f"Could not remove file from Supabase storage: {e}")

    res = client.table("documents").delete().eq("id", document_id).execute()
    return len(res.data) > 0 if res.data else True


def retrieve(query_vector: list[float], top_k: int) -> list[dict[str, Any]]:
    """Runs vector similarity search via the Supabase match_chunks RPC."""
    client = get_supabase()
    res = client.rpc(
        "match_chunks",
        {
            "query_embedding": query_vector,
            "match_count": top_k,
        },
    ).execute()
    return res.data or []
