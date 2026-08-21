"""Tool: Semantic vector search over India Economic Survey documents."""
from typing import Any
from app.rag.retriever import retrieve_survey_chunks


def search_surveys(
    query: str,
    years: list[str] | None = None,
    chapters: list[str] | None = None,
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """
    Search the India Economic Survey database for relevant sections, tables, and statistics.

    Args:
        query: The question or search query string.
        years: Optional list of survey years to restrict search (e.g. ['2023-24', '2024-25']).
        chapters: Optional list of chapter names or keywords to filter by.
        top_k: Number of chunks to retrieve (default: 3 to save tokens).

    Returns:
        List of matching chunks with metadata (year, page_number, chapter, text, similarity).
    """
    return retrieve_survey_chunks(
        query=query,
        top_k=top_k,
        filter_years=years,
        filter_chapters=chapters,
    )
