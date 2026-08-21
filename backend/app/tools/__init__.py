"""Claude Agent Tools Package for India Economic Survey Intelligence."""
from typing import Any
from app.tools.search_surveys import search_surveys
from app.tools.compare_years import compare_years
from app.tools.get_indicator import get_indicator
from app.tools.calculate import calculate
from app.tools.verify_sources import verify_sources

# Anthropic Tool Calling Definitions (compact schemas to save tokens)
CLAUDE_TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_surveys",
        "description": "Search the India Economic Survey database for relevant sections, statistics, tables, and policy analysis.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Specific search query or economic topic.",
                },
                "years": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional survey years to filter by (e.g. ['2023-24', '2024-25']).",
                },
                "chapters": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional chapter keywords to filter by.",
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of passages to retrieve (default: 3).",
                    "default": 3,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "compare_years",
        "description": "Compare economic indicators, growth figures, or fiscal metrics across multiple Economic Survey years.",
        "input_schema": {
            "type": "object",
            "properties": {
                "indicator_name": {
                    "type": "string",
                    "description": "Economic metric to compare (e.g. 'GDP Growth', 'Fiscal Deficit', 'CPI Inflation').",
                },
                "years": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of survey years to compare (e.g. ['2021-22', '2022-23', '2023-24']).",
                },
            },
            "required": ["indicator_name", "years"],
        },
    },
    {
        "name": "get_indicator",
        "description": "Retrieve canonical macroeconomic statistics (GDP, Inflation, Fiscal Deficit, Forex, Sectoral Growth).",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Indicator name (e.g. 'gdp', 'inflation', 'fiscal_deficit', 'forex', 'services', 'agriculture', 'capex').",
                },
                "year": {
                    "type": "string",
                    "description": "Specific survey year (e.g. '2023-24').",
                },
            },
            "required": ["name"],
        },
    },
    {
        "name": "calculate",
        "description": "Perform deterministic mathematical calculations (percentage changes, growth rates, CAGR, ratios) to avoid math hallucinations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression (e.g. '((9.5 - 5.9) / 5.9) * 100').",
                },
                "description": {
                    "type": "string",
                    "description": "What this calculation represents.",
                },
            },
            "required": ["expression"],
        },
    },
    {
        "name": "verify_sources",
        "description": "Verify extracted claims against database chunk IDs to ensure factual accuracy and citation integrity.",
        "input_schema": {
            "type": "object",
            "properties": {
                "claims": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of statements or numbers to verify.",
                },
                "chunk_ids": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": "Database IDs of the cited chunks.",
                },
            },
            "required": ["claims", "chunk_ids"],
        },
    },
]


def execute_tool(name: str, tool_input: dict[str, Any]) -> Any:
    """Dispatches a tool call by name to its Python implementation."""
    if name == "search_surveys":
        return search_surveys(
            query=tool_input["query"],
            years=tool_input.get("years"),
            chapters=tool_input.get("chapters"),
            top_k=tool_input.get("top_k", 3),
        )
    elif name == "compare_years":
        return compare_years(
            indicator_name=tool_input["indicator_name"],
            years=tool_input["years"],
        )
    elif name == "get_indicator":
        return get_indicator(
            name=tool_input["name"],
            year=tool_input.get("year"),
        )
    elif name == "calculate":
        return calculate(
            expression=tool_input["expression"],
            description=tool_input.get("description", ""),
        )
    elif name == "verify_sources":
        return verify_sources(
            claims=tool_input["claims"],
            chunk_ids=tool_input["chunk_ids"],
        )
    else:
        raise ValueError(f"Unknown tool: {name}")


__all__ = [
    "search_surveys",
    "compare_years",
    "get_indicator",
    "calculate",
    "verify_sources",
    "CLAUDE_TOOLS",
    "execute_tool",
]
