import time
import logging
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks
from app.services.auth_service import require_admin
from app.services.storage_service import upload_pdf_to_storage, delete_pdf_from_storage
from app.services.pdf_service import extract_chunks
from app.rag.embeddings import embed_texts
from app.supabase_client import get_supabase
from app.schemas.auth import CurrentUser
from app.schemas.surveys import SurveyOut

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/surveys", tags=["admin"])


def _process_and_index_survey(survey_id: int, pdf_bytes: bytes, year: str) -> None:
    """Background task to extract page-aware chunks, compute BGE-M3 embeddings, and save to Supabase."""
    client = get_supabase()
    try:
        logger.info(f"Starting chunk extraction for survey id={survey_id}, year={year}")
        chunks = extract_chunks(pdf_bytes, year=year, survey_id=survey_id)

        if not chunks:
            client.table("surveys").update({"status": "error"}).eq("id", survey_id).execute()
            logger.error(f"No text extracted from survey id={survey_id}")
            return

        texts = [c["text"] for c in chunks]
        logger.info(f"Computing BGE-M3 1024-dim embeddings for {len(texts)} chunks...")
        vectors = embed_texts(texts)

        # Attach embeddings to chunk dicts
        db_rows = []
        for c, vec in zip(chunks, vectors):
            db_rows.append({
                "survey_id": survey_id,
                "year": c["year"],
                "page_number": c["page_number"],
                "chapter_title": c.get("chapter_title"),
                "section_title": c.get("section_title"),
                "chunk_index": c["chunk_index"],
                "text": c["text"],
                "embedding": vec,
                "is_table": c.get("is_table", False),
            })

        # Batch insert into survey_chunks in smaller batches of 20 with exponential retry
        batch_size = 20
        total_batches = (len(db_rows) + batch_size - 1) // batch_size
        logger.info(f"Inserting {len(db_rows)} chunks in {total_batches} batches...")

        for idx, i in enumerate(range(0, len(db_rows), batch_size), start=1):
            batch = db_rows[i : i + batch_size]
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    client.table("survey_chunks").insert(batch).execute()
                    break
                except Exception as insert_err:
                    if attempt < max_retries - 1:
                        wait_sec = (attempt + 1) * 2
                        logger.warning(
                            f"Batch {idx}/{total_batches} insert failed ({insert_err}). "
                            f"Retrying in {wait_sec}s (attempt {attempt + 1}/{max_retries})..."
                        )
                        time.sleep(wait_sec)
                    else:
                        logger.error(f"Batch {idx}/{total_batches} insert permanently failed after {max_retries} attempts.")
                        raise insert_err

        # Update survey status to ready
        max_page = max((c["page_number"] for c in chunks), default=1)
        client.table("surveys").update({
            "status": "ready",
            "num_chunks": len(chunks),
            "total_pages": max_page,
        }).eq("id", survey_id).execute()

        logger.info(f"Successfully indexed survey id={survey_id} ({len(chunks)} chunks, {max_page} pages)")

    except Exception as e:
        logger.error(f"Error processing survey id={survey_id}: {e}", exc_info=True)
        try:
            client.table("surveys").update({"status": "error"}).eq("id", survey_id).execute()
        except Exception:
            pass


@router.post("/upload", response_model=SurveyOut)
async def upload_survey(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    year: str = Form(...),              # e.g. "2023-24"
    title: str | None = Form(None),
    volume: str | None = Form(None),
    admin_user: CurrentUser = Depends(require_admin),
):
    """
    Admin-only: Uploads an Economic Survey PDF, archives to Storage, and triggers BGE-M3 vector indexing.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported for Economic Surveys.")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(400, "Uploaded file is empty.")

    survey_title = title or f"Economic Survey {year}" + (f" - {volume}" if volume else "")

    # 1. Upload to Supabase Storage
    storage_path = upload_pdf_to_storage(
        filename=file.filename,
        content=pdf_bytes,
        year=year,
    )

    # 2. Insert initial survey record
    client = get_supabase()
    insert_res = client.table("surveys").insert({
        "year": year,
        "title": survey_title,
        "volume": volume,
        "storage_path": storage_path,
        "status": "processing",
        "num_chunks": 0,
    }).execute()

    if not insert_res.data:
        raise HTTPException(500, "Failed to create survey record.")

    survey_data = insert_res.data[0]
    survey_id = survey_data["id"]

    # 3. Trigger asynchronous background processing & indexing
    background_tasks.add_task(_process_and_index_survey, survey_id, pdf_bytes, year)

    return survey_data


@router.get("", response_model=list[SurveyOut])
def list_surveys(admin_user: CurrentUser = Depends(require_admin)):
    """Admin-only: Lists all uploaded surveys and their indexing statuses."""
    client = get_supabase()
    res = client.table("surveys").select("*").order("created_at", desc=True).execute()
    return res.data or []


@router.delete("/{survey_id}")
def delete_survey(
    survey_id: int,
    admin_user: CurrentUser = Depends(require_admin),
):
    """Admin-only: Deletes a survey and its associated chunks & storage file."""
    client = get_supabase()

    # Get storage path
    survey_res = client.table("surveys").select("storage_path").eq("id", survey_id).execute()
    if not survey_res.data:
        raise HTTPException(404, "Survey not found.")

    storage_path = survey_res.data[0].get("storage_path")
    if storage_path:
        delete_pdf_from_storage(storage_path)

    # Deleting survey cascades chunks in PostgreSQL
    del_res = client.table("surveys").delete().eq("id", survey_id).execute()
    return {"deleted": survey_id, "success": True}
