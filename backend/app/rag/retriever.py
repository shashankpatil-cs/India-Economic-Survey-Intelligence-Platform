"""Vector similarity retriever using the match_survey_chunks Supabase RPC."""
import logging
from typing import Any
from app.supabase_client import get_supabase
from app.rag.embeddings import embed_query

logger = logging.getLogger(__name__)


def retrieve_survey_chunks(
    query: str,
    top_k: int = 3,
    filter_years: list[str] | None = None,
    filter_chapters: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Embeds the query with BGE-M3 and searches survey_chunks using the match_survey_chunks RPC.

    Returns:
        List of dicts: id, survey_id, year, page_number, chapter_title,
                       section_title, chunk_index, text, similarity
    """
    try:
        query_vec = embed_query(query)
        client = get_supabase()

        params = {
            "query_embedding": query_vec,
            "match_count": top_k,
            "filter_years": filter_years if filter_years else None,
            "filter_chapters": filter_chapters if filter_chapters else None,
        }

        res = client.rpc("match_survey_chunks", params).execute()
        return res.data or []
    except Exception as e:
        logger.error(f"Error retrieving survey chunks: {e}")
        return []
