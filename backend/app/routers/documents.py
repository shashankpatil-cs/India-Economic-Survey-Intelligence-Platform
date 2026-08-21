from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas import DocumentOut
from app.chunking import extract_text, chunk_text
from app.embeddings import embed_texts
from app.config import settings
from app import supabase_service

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = (".txt", ".md", ".pdf")


@router.post("", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(400, f"Unsupported file type. Allowed: {ALLOWED_EXTENSIONS}")

    content = await file.read()
    text = extract_text(file.filename, content)
    if not text.strip():
        raise HTTPException(400, "Could not extract any text from this file.")

    pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not pieces:
        raise HTTPException(400, "Document produced no chunks.")

    vectors = embed_texts(pieces)

    # 1. Upload original file to Supabase storage bucket (optional/best-effort)
    storage_path = supabase_service.upload_file_to_storage(
        filename=file.filename,
        content=content,
        content_type=file.content_type,
    )

    # 2. Insert document record into Supabase DB
    doc = supabase_service.insert_document(
        filename=file.filename,
        content_type=file.content_type,
        num_chunks=len(pieces),
        storage_path=storage_path,
    )

    # 3. Insert chunks with embeddings into Supabase DB
    supabase_service.insert_chunks(
        document_id=doc["id"],
        chunks=pieces,
        vectors=vectors,
    )

    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents():
    return supabase_service.list_documents()


@router.delete("/{document_id}")
def delete_document(document_id: int):
    deleted = supabase_service.delete_document(document_id)
    if not deleted:
        raise HTTPException(404, "Document not found")
    return {"deleted": document_id}
