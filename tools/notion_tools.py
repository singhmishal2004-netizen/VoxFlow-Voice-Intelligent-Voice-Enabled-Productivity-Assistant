import asyncio
import logging
import shutil
from pathlib import Path

from core.config import (
    NOTION_API_KEY,
    NOTION_ALLOWED_TOOLS
)

from tools.mcp_client import create_stdio_toolset


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def create_notion_toolset():
    """Configure Notion MCP with read-only tools."""

    if not NOTION_API_KEY or not NOTION_API_KEY.strip():
        raise ValueError("NOTION_API_KEY is missing.")

    node_path = shutil.which("node")

    if not node_path:
        raise RuntimeError("Node.js is not installed.")

    server_path = (
        PROJECT_ROOT
        / "node_modules"
        / "@notionhq"
        / "notion-mcp-server"
        / "bin"
        / "cli.mjs"
    )

    if not server_path.exists():
        raise FileNotFoundError(
            "Notion MCP server not found. "
            "Install it using npm."
        )

    return create_stdio_toolset(
        server_id="notion",
        command=node_path,
        args=[str(server_path)],
        env={
            "NOTION_TOKEN": NOTION_API_KEY.strip()
        },
        allowed_tools=NOTION_ALLOWED_TOOLS
    )


async def test_notion_connection():
    """Test MCP connection and discover allowed tools."""

    toolset = create_notion_toolset()

    try:
        await toolset.setup()

        tools = toolset.tools

        if not tools:
            raise RuntimeError(
                "No permitted Notion tools discovered."
            )

        print("\nNotion MCP connected successfully!")

        print(f"\nAvailable tools: {len(tools)}")

        for tool in tools:
            print(f" - {tool.id}")

    finally:
        await toolset.aclose()


if __name__ == "__main__":
    asyncio.run(test_notion_connection())