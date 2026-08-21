"""Tool: Compare economic metrics across multiple Economic Survey years."""
from typing import Any
from app.rag.retriever import retrieve_survey_chunks


def compare_years(
    indicator_name: str,
    years: list[str],
    top_k_per_year: int = 2,
) -> dict[str, Any]:
    """
    Retrieves and aligns economic data for a given indicator across multiple specified years.

    Args:
        indicator_name: The metric or topic to compare (e.g. 'GDP Growth', 'Fiscal Deficit', 'CPI Inflation').
        years: List of survey years to compare (e.g. ['2021-22', '2022-23', '2023-24']).
        top_k_per_year: Number of chunks per year to retrieve.

    Returns:
        Dict mapping year to matching passages and statistics for comparative analysis.
    """
    comparison_data: dict[str, list[dict[str, Any]]] = {}

    for year in years:
        query = f"{indicator_name} data statistics trend for year {year}"
        chunks = retrieve_survey_chunks(
            query=query,
            top_k=top_k_per_year,
            filter_years=[year],
        )
        comparison_data[year] = [
            {
                "id": c.get("id"),
                "page": c.get("page_number"),
                "chapter": c.get("chapter_title"),
                "text": c.get("text"),
                "score": round(float(c.get("similarity", 0.0)), 3),
            }
            for c in chunks
        ]

    return {
        "indicator": indicator_name,
        "years_analyzed": years,
        "data_by_year": comparison_data,
    }
