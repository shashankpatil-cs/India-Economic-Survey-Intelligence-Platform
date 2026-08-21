"""Page-aware, structure-preserving PDF ingestion for India Economic Survey PDFs.

Extraction strategy:
  1. Page-by-page text extraction via pdfplumber (better table/layout handling)
  2. Chapter detection:   lines in ALL CAPS or matching numbered patterns like "CHAPTER 1"
  3. Section detection:   lines matching numbered sub-headings like "1.1", "2.3 Title"
  4. Table detection:     pdfplumber table objects on the same page
  5. Chunking:            ~700 char chunks with 100-char overlap, preserving metadata per chunk

Output: list of chunk dicts ready for BGE-M3 embedding and Supabase insertion.
"""
import io
import re
import logging
from typing import Any

logger = logging.getLogger(__name__)

# --- Regex patterns for chapter / section detection ---
_CHAPTER_RE = re.compile(
    r"^(CHAPTER\s+\d+|CHAPTER\s+[IVX]+|\d+\.\s+[A-Z][A-Z\s]{5,})", re.IGNORECASE
)
_SECTION_RE = re.compile(r"^(\d+\.\d+[\.\d]*)\s+\S")  # e.g. "1.1 Overview", "2.3.4 Data"

CHUNK_SIZE    = 700   # characters
CHUNK_OVERLAP = 100


def _detect_chapter(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    # All-caps line (likely a chapter heading)
    if stripped.isupper() and len(stripped) > 5:
        return True
    return bool(_CHAPTER_RE.match(stripped))


def _detect_section(line: str) -> bool:
    return bool(_SECTION_RE.match(line.strip()))


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping character-level chunks."""
    text = " ".join(text.split())  # normalize whitespace
    if not text:
        return []
    chunks, start = [], 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            # prefer sentence boundary
            boundary = text.rfind(". ", start, end)
            if boundary == -1 or boundary < start + chunk_size * 0.5:
                boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary + 1
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - overlap, start + 1)
    return chunks


def extract_chunks(
    pdf_bytes: bytes,
    year: str,
    survey_id: int | None = None,
) -> list[dict[str, Any]]:
    """
    Extract page-aware, structure-tagged chunks from an Economic Survey PDF.

    Args:
        pdf_bytes: Raw bytes of the uploaded PDF file.
        year:      Survey year string, e.g. '2023-24'.
        survey_id: FK to the surveys table row (set after DB insertion).

    Returns:
        List of chunk dicts with keys:
          survey_id, year, page_number, chapter_title, section_title,
          chunk_index, text, is_table
    """
    try:
        import pdfplumber
    except ImportError:
        raise RuntimeError("pdfplumber is required: pip install pdfplumber")

    results: list[dict[str, Any]] = []
    chunk_index = 0
    current_chapter: str | None = None
    current_section: str | None = None

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        total_pages = len(pdf.pages)
        logger.info(f"Processing {total_pages} pages for survey year={year}")

        for page_num, page in enumerate(pdf.pages, start=1):
            # --- Extract tables first (they get their own chunks) ---
            tables = page.extract_tables() or []
            for table in tables:
                table_lines = []
                for row in table:
                    row_text = " | ".join(cell or "" for cell in row)
                    table_lines.append(row_text)
                table_text = "\n".join(table_lines).strip()
                if table_text:
                    results.append({
                        "survey_id":     survey_id,
                        "year":          year,
                        "page_number":   page_num,
                        "chapter_title": current_chapter,
                        "section_title": current_section,
                        "chunk_index":   chunk_index,
                        "text":          table_text[:1500],  # cap table chunks
                        "is_table":      True,
                    })
                    chunk_index += 1

            # --- Extract regular text ---
            page_text = page.extract_text() or ""
            if not page_text.strip():
                continue

            # Update chapter / section tracking from this page's lines
            for line in page_text.splitlines():
                if _detect_chapter(line):
                    current_chapter = line.strip()[:200]
                    current_section = None
                elif _detect_section(line):
                    current_section = line.strip()[:200]

            # Chunk the page text
            for piece in _chunk_text(page_text):
                results.append({
                    "survey_id":     survey_id,
                    "year":          year,
                    "page_number":   page_num,
                    "chapter_title": current_chapter,
                    "section_title": current_section,
                    "chunk_index":   chunk_index,
                    "text":          piece,
                    "is_table":      False,
                })
                chunk_index += 1

    logger.info(f"Extracted {len(results)} chunks from {total_pages} pages")
    return results
