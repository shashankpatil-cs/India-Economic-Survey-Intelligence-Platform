"""Tool: Extract specific macro-economic indicators from Economic Surveys."""
from typing import Any
from app.rag.retriever import retrieve_survey_chunks

# Canonical indicator search mappings
INDICATOR_KEYWORDS = {
    "gdp": "real GDP growth rate nominal gross domestic product",
    "inflation": "consumer price index CPI WPI headline retail inflation",
    "fiscal_deficit": "fiscal deficit percentage of GDP revenue deficit borrowing",
    "forex": "foreign exchange reserves import cover balance of payments",
    "current_account": "current account deficit CAD merchandise trade deficit exports imports",
    "agriculture": "agriculture and allied sectors gross value added GVA foodgrain production",
    "industry": "industrial growth index of industrial production IIP manufacturing sector",
    "services": "services sector growth PMI services software financial real estate",
    "capex": "capital expenditure public investment infrastructure spending",
}


def get_indicator(
    name: str,
    year: str | None = None,
) -> dict[str, Any]:
    """
    Directly retrieves context and statistics for a major Indian macroeconomic indicator.

    Args:
        name: The indicator name (e.g. 'gdp', 'inflation', 'fiscal_deficit', 'forex', 'services', 'agriculture', 'capex').
        year: Optional specific survey year (e.g. '2023-24').

    Returns:
        Structured indicator evidence with page numbers and excerpts.
    """
    key = name.lower().replace(" ", "_")
    search_phrase = INDICATOR_KEYWORDS.get(key, name)
    if year:
        search_phrase = f"{search_phrase} for financial year {year}"

    years_filter = [year] if year else None
    chunks = retrieve_survey_chunks(
        query=search_phrase,
        top_k=3,
        filter_years=years_filter,
    )

    return {
        "indicator": name,
        "year": year or "all available",
        "evidence": [
            {
                "id": c.get("id"),
                "year": c.get("year"),
                "page": c.get("page_number"),
                "chapter": c.get("chapter_title"),
                "section": c.get("section_title"),
                "text": c.get("text"),
                "score": round(float(c.get("similarity", 0.0)), 3),
            }
            for c in chunks
        ],
    }
