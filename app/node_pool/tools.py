import logging
from typing import Any, Dict

from duckduckgo_search import DDGS

logger = logging.getLogger(__name__)


def duckduckgo_search(query: str) -> str:
    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=3)
            if results:
                return "\n".join(f"- {result['title']}: {result['body']}" for result in results)
            return "No web results found."
    except Exception:
        logger.exception("Web search failed")
        return "Web search failed. Please try again later."


def tool_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("question")
    if not query:
        raise ValueError("Missing 'question' for tool node.")

    state["final_answer"] = f"(From DuckDuckGo Search)\n{duckduckgo_search(query)}"
    return state
