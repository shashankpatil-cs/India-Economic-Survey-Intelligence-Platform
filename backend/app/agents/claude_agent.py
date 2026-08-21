"""Token-budgeted Autonomous Claude Agent for India Economic Survey Intelligence."""
import json
import logging
import re
from typing import Any
import anthropic

from app.config import settings
from app.tools import CLAUDE_TOOLS, execute_tool

logger = logging.getLogger(__name__)

# Concise system prompt (under 180 tokens) to save tokens on free tier
SYSTEM_PROMPT = """You are an expert India Economic Survey Intelligence analyst.
Rules:
1. Answer using ONLY facts retrieved via tools. If data is not in surveys, state you don't know.
2. Cite exact sources inline: [Survey YYYY-YY, Chapter Title, Page N].
3. For math (growth %, CAGR, ratios), ALWAYS use the `calculate` tool to prevent errors.
4. When numerical trend/comparison data is found, output a JSON chart block at the very end formatted as:
```chart_data
{"type": "bar"|"line", "title": "Chart Title", "xAxis": "year", "series": ["metric1"], "data": [{"year": "2022-23", "metric1": 7.2}]}
```"""

MAX_AGENT_TURNS = 5  # Allow sufficient turns for search, verification, and synthesis


def _extract_chart_data(text: str) -> tuple[str, dict[str, Any] | None]:
    """Extracts and strips optional ```chart_data JSON block from the assistant's response."""
    chart_pattern = re.compile(r"```chart_data\s*(\{.*?\})\s*```", re.DOTALL)
    match = chart_pattern.search(text)
    if match:
        try:
            chart_json = json.loads(match.group(1))
            clean_text = chart_pattern.sub("", text).strip()
            return clean_text, chart_json
        except Exception as e:
            logger.warning(f"Could not parse chart_data JSON: {e}")
    return text, None


def run_claude_agent(
    question: str,
    conversation_history: list[dict[str, str]] | None = None,
    filter_years: list[str] | None = None,
) -> dict[str, Any]:
    """
    Executes the token-optimized Claude tool-calling loop.

    Returns:
        {
            "answer": str,
            "sources": list[dict],
            "chart_data": dict | None,
        }
    """
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Please add it to backend/.env"
        )

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    # Context enrichment if year filters are applied
    user_prompt = question
    if filter_years:
        user_prompt += f"\n(Target Survey Years: {', '.join(filter_years)})"

    messages: list[dict[str, Any]] = []

    # Include recent conversation turns if provided (capped at last 3 turns to save tokens)
    if conversation_history:
        for turn in conversation_history[-3:]:
            messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_prompt})

    collected_sources: list[dict[str, Any]] = []
    seen_chunk_ids: set[int] = set()

    turn = 0
    final_text = ""

    while turn < MAX_AGENT_TURNS:
        turn += 1
        logger.info(f"Running Claude Agent turn {turn}/{MAX_AGENT_TURNS} with model {settings.claude_model}")

        response = client.messages.create(
            model=settings.claude_model,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            tools=CLAUDE_TOOLS,
            messages=messages,
        )

        assistant_content = response.content
        messages.append({"role": "assistant", "content": assistant_content})

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in assistant_content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input
                    tool_use_id = block.id

                    logger.info(f"Claude invoking tool: {tool_name} with input: {tool_input}")
                    try:
                        result = execute_tool(tool_name, tool_input)

                        # Accumulate sources if tool returned chunks or evidence
                        _extract_sources_from_tool_result(result, collected_sources, seen_chunk_ids)

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": json.dumps(result),
                        })
                    except Exception as err:
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "is_error": True,
                            "content": f"Tool execution failed: {err}",
                        })

            # Send tool results back to Claude
            messages.append({"role": "user", "content": tool_results})
        else:
            # Reached complete final answer
            final_text = "".join(
                block.text for block in assistant_content if hasattr(block, "text") and block.type == "text"
            ).strip()
            break

    # If loop ended while still requesting tools, force a final synthesis turn
    if not final_text:
        messages.append({
            "role": "user",
            "content": "Please synthesize your final grounded answer with official inline page citations based on all the retrieved evidence above."
        })
        final_resp = client.messages.create(
            model=settings.claude_model,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        final_text = "".join(
            b.text for b in final_resp.content if hasattr(b, "text") and b.type == "text"
        ).strip()

    clean_answer, chart_data = _extract_chart_data(final_text)

    return {
        "answer": clean_answer or "No conclusive evidence found in the specified Economic Surveys.",
        "sources": collected_sources,
        "chart_data": chart_data,
    }


def _extract_sources_from_tool_result(
    result: Any,
    collected: list[dict[str, Any]],
    seen_ids: set[int],
) -> None:
    """Helper to parse chunk citations from various tool response structures."""
    if isinstance(result, list):
        for item in result:
            if isinstance(item, dict) and "text" in item:
                _add_source(item, collected, seen_ids)
    elif isinstance(result, dict):
        if "data_by_year" in result:
            for year_chunks in result["data_by_year"].values():
                for item in year_chunks:
                    _add_source(item, collected, seen_ids)
        elif "evidence" in result:
            for item in result["evidence"]:
                _add_source(item, collected, seen_ids)


def _add_source(
    item: dict[str, Any],
    collected: list[dict[str, Any]],
    seen_ids: set[int],
) -> None:
    cid = item.get("id") or item.get("chunk_index")
    if cid and cid in seen_ids:
        return
    if cid:
        seen_ids.add(cid)

    collected.append({
        "survey_id": item.get("survey_id", 0),
        "year": item.get("year", "N/A"),
        "page_number": item.get("page_number") or item.get("page", 0),
        "chapter_title": item.get("chapter_title") or item.get("chapter"),
        "section_title": item.get("section_title") or item.get("section"),
        "chunk_index": item.get("chunk_index", 0),
        "text": item.get("text", "")[:400],  # truncated snippet
        "score": float(item.get("score") or item.get("similarity", 0.0)),
    })
