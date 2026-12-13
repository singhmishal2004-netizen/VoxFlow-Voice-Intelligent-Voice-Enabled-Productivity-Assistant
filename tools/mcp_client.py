import asyncio
import logging
import shutil
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from livekit.agents import mcp

from core.config import (
    GMAIL_ALLOWED_TOOLS,
    GMAIL_CLIENT_ID,
    GMAIL_CLIENT_SECRET,
    GMAIL_MCP_URL,
    GMAIL_REFRESH_TOKEN,
    GMAIL_SCOPES,
    GMAIL_TOKEN_URI,
    MCP_TIMEOUT,
    MAX_MCP_RESULT_CHARS,
    NOTION_ALLOWED_TOOLS,
    NOTION_API_KEY
)

logger = logging.getLogger(__name__)


def compress_mcp_result(
    ctx: mcp.MCPToolResultContext
) -> str:
    """Limit MCP tool results before sending them to LLM."""

    parts = []

    for item in ctx.result.content:

        if getattr(item, "type", None) == "text":
            parts.append(item.text)

    result = "\n".join(parts)

    if not result:
        return "No text content returned by the tool."

    if len(result) > MAX_MCP_RESULT_CHARS:

        logger.info(
            "Truncating MCP result from %s characters",
            len(result)
        )

        result = (
            result[:MAX_MCP_RESULT_CHARS]
            + "\n[Result truncated]"
        )

    return result


class RestrictedStdioServer(mcp.MCPServerStdio):
    """Local MCP server with restricted tool access."""

    def __init__(self, *, allowed_tools, **kwargs):

        super().__init__(**kwargs)

        self.allowed_tools = set(allowed_tools)

    async def list_tools(self, **kwargs):

        tools = await super().list_tools(**kwargs)

        return [
            tool for tool in tools
            if tool.id in self.allowed_tools
        ]


def create_stdio_toolset(
    server_id: str,
    command: str,
    args: list[str],
    env: dict[str, str],
    allowed_tools: list[str]
):
    """Create a local MCP toolset."""

    server = RestrictedStdioServer(
        command=command,
        args=args,
        env=env,
        allowed_tools=allowed_tools,
        client_session_timeout_seconds=MCP_TIMEOUT,
        tool_result_resolver=compress_mcp_result
    )

    return mcp.MCPToolset(
        id=server_id,
        mcp_server=server
    )


def create_http_toolset(
    server_id: str,
    url: str,
    allowed_tools: list[str],
    headers: dict[str, str] | None = None
):
    """Create a remote MCP toolset."""

    server = mcp.MCPServerHTTP(
        url=url,
        transport_type="streamable_http",
        headers=headers or {},
        allowed_tools=allowed_tools,
        timeout=MCP_TIMEOUT,
        client_session_timeout_seconds=MCP_TIMEOUT,
        tool_result_resolver=compress_mcp_result
    )

    return mcp.MCPToolset(
        id=server_id,
        mcp_server=server
    )


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def create_notion_toolset():

    if not NOTION_API_KEY:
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
            "Notion MCP server is not installed."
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


def get_gmail_access_token():
    """Generate an access token using the refresh token."""

    if not all([
        GMAIL_CLIENT_ID,
        GMAIL_CLIENT_SECRET,
        GMAIL_REFRESH_TOKEN,
        GMAIL_TOKEN_URI
    ]):
        raise ValueError("Gmail OAuth credentials are missing.")

    credentials = Credentials(
        token=None,
        refresh_token=GMAIL_REFRESH_TOKEN,
        token_uri=GMAIL_TOKEN_URI,
        client_id=GMAIL_CLIENT_ID,
        client_secret=GMAIL_CLIENT_SECRET,
        scopes=GMAIL_SCOPES
    )

    credentials.refresh(Request())

    return credentials.token


async def create_gmail_toolset():
    """Connect to Google's official Gmail MCP server."""

    access_token = await asyncio.to_thread(
        get_gmail_access_token
    )

    return create_http_toolset(
        server_id="gmail",
        url=GMAIL_MCP_URL,
        allowed_tools=GMAIL_ALLOWED_TOOLS,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )


async def get_mcp_toolsets():
    """Initialize all configured MCP toolsets."""

    toolsets = []

    try:
        notion = create_notion_toolset()
        toolsets.append(notion)

        logger.info("Notion MCP configured")

    except Exception as e:
        logger.warning(
            "Notion unavailable: %s",
            type(e).__name__
        )

    try:
        gmail = await create_gmail_toolset()
        toolsets.append(gmail)

        logger.info("Gmail MCP configured")

    except Exception as e:
        logger.warning(
            "Gmail unavailable: %s",
            type(e).__name__
        )

    return toolsets


async def test_mcp_connections():

    toolsets = await get_mcp_toolsets()

    for toolset in toolsets:

        try:
            await toolset.setup()

            print(f"\n{toolset.id} MCP connected")

            if not toolset.tools:
                print("No permitted tools discovered.")

            for tool in toolset.tools:
                print(f" - {tool.id}")

        except Exception as e:
            print(
                f"{toolset.id} connection failed: "
                f"{type(e).__name__}"
            )

        finally:
            await toolset.aclose()


if __name__ == "__main__":
    asyncio.run(test_mcp_connections())