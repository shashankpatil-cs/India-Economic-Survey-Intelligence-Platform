"""Tool: Verify facts and claims against exact retrieved chunk text and page numbers."""
from typing import Any
from app.supabase_client import get_supabase


def verify_sources(
    claims: list[str],
    chunk_ids: list[int],
) -> dict[str, Any]:
    """
    Verifies that specific numerical or factual claims are backed by the text in the retrieved chunks.

    Args:
        claims: List of factual claims or numbers to verify (e.g. ['GDP growth was 8.2% in FY24']).
        chunk_ids: List of database chunk IDs cited as evidence.

    Returns:
        Verification report with chunk text matching and status.
    """
    if not chunk_ids:
        return {"verified": False, "reason": "No chunk IDs provided for verification."}

    try:
        client = get_supabase()
        res = client.table("survey_chunks").select("id, year, page_number, chapter_title, text").in_("id", chunk_ids).execute()
        chunks = res.data or []

        combined_text = " ".join(c.get("text", "") for c in chunks).lower()

        verification_results = []
        for claim in claims:
            # Check key tokens/numbers in claim
            tokens = [t.strip(",. %") for t in claim.split() if len(t) > 2]
            matched_tokens = [t for t in tokens if t.lower() in combined_text]
            match_ratio = len(matched_tokens) / max(len(tokens), 1)

            verification_results.append({
                "claim": claim,
                "confidence": round(match_ratio, 2),
                "is_verified": match_ratio >= 0.5,
            })

        all_verified = all(r["is_verified"] for r in verification_results)

        return {
            "all_verified": all_verified,
            "results": verification_results,
            "evidence_chunks": [
                {
                    "id": c.get("id"),
                    "year": c.get("year"),
                    "page": c.get("page_number"),
                    "chapter": c.get("chapter_title"),
                }
                for c in chunks
            ],
        }
    except Exception as e:
        return {"verified": False, "error": str(e)}
