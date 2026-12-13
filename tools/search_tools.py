import logging
from typing import Literal

from tavily import AsyncTavilyClient
from livekit.agents import function_tool

from core.config import (
    TAVILY_API_KEY,
    MAX_SEARCH_RESULTS,
    MAX_CONTENT_LENGTH,
    SEARCH_DEPTH,
    SEARCH_TIMEOUT
)

logger = logging.getLogger(__name__)


@function_tool
async def web_search(
    query: str,
    time_range: Literal[
        "day", "week", "month", "year"
    ] | None = None
) -> str:
    """
    Search the internet for information.

    Args:
        query: Concise search query.
        time_range: Use day for today's information,
            week for recent events, month for recent
            developments, and None for general searches.
    """

    if not TAVILY_API_KEY:
        return "Web search is not configured."

    if not query.strip():
        return "Search query cannot be empty."

    try:
        logger.info("Executing Tavily web search")

        client = AsyncTavilyClient(
            api_key=TAVILY_API_KEY
        )

        response = await client.search(
            query=query,
            search_depth=SEARCH_DEPTH,
            max_results=MAX_SEARCH_RESULTS,
            include_raw_content=False,
            include_answer=False,
            include_images=False,
            auto_parameters=False,
            time_range=time_range,
            timeout=SEARCH_TIMEOUT
        )

        results = response.get("results", [])

        if not results:
            return "No relevant search results found."

        formatted_results = []

        for result in results[:MAX_SEARCH_RESULTS]:

            title = result.get("title", "")[:150]
            content = result.get("content", "")
            url = result.get("url", "")

            # Normalize whitespace and limit content
            content = " ".join(content.split())
            content = content[:MAX_CONTENT_LENGTH]

            formatted_results.append(
                f"Title: {title}\n"
                f"Content: {content}\n"
                f"Source: {url}"
            )

        return "\n\n".join(formatted_results)

    except Exception as e:
        logger.warning(
            "Tavily search failed: %s",
            type(e).__name__
        )

        return (
            "Web search is temporarily unavailable. "
            "Please try again later."
        )