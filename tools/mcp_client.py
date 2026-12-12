import logging

from livekit.agents import mcp

from core.config import (
    MCP_TIMEOUT,
    MAX_MCP_RESULT_CHARS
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