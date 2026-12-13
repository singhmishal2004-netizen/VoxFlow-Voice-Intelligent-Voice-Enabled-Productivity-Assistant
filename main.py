import logging

from livekit.agents import (
    AgentServer,
    JobContext,
    cli
)

from core.config import validate_config
from core.voice_pipeline import create_session
from agents.voice_agent import VoxFlowAgent
from tools.mcp_client import get_mcp_toolsets


# Basic logging
logging.basicConfig(level=logging.INFO)
logging.getLogger("groq").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("httpx2").setLevel(logging.WARNING)
logging.getLogger("httpcore2").setLevel(logging.WARNING)

logger = logging.getLogger("VoxFlow")


# Initialize LiveKit agent server
server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    """Entry point for each voice agent session."""

    logger.info("Starting VoxFlow session")

    # Create voice pipeline
    session = create_session()

    # Initialize configured MCP toolsets
    mcp_toolsets = await get_mcp_toolsets()

    # Initialize voice agent
    agent = VoxFlowAgent(
        mcp_toolsets=mcp_toolsets
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=agent
    )

    # Connect to LiveKit room
    await ctx.connect()

    logger.info("VoxFlow connected successfully")


if __name__ == "__main__":

    # Validate required environment variables
    validate_config()

    # Start LiveKit agent server
    cli.run_app(server)