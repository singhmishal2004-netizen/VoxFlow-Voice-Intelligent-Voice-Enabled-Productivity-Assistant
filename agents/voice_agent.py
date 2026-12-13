import logging
import re
from datetime import date

from livekit.agents import Agent, APIError, llm
from livekit.agents.llm import StopResponse

from agents.prompts import SYSTEM_PROMPT, WELCOME_MESSAGE
from agents.supervisor import ToolSupervisor
from core.config import (
    GMAIL_ALLOWED_TOOLS,
    MAX_HISTORY_ITEMS,
    NOTION_ALLOWED_TOOLS
)
from tools.search_tools import web_search

logger = logging.getLogger(__name__)


class VoxFlowAgent(Agent):

    def __init__(self, mcp_toolsets=None):

        current_date = date.today().isoformat()

        super().__init__(
            instructions=(
                f"{SYSTEM_PROMPT}\n"
                f"Current date: {current_date}"
            ),
            tools=[
                web_search,
                *(mcp_toolsets or [])
            ]
        )

        self.supervisor = ToolSupervisor()

        self.route_user_id = None
        self.selected_services = []

        self.previous_query = ""
        self.previous_services = []

    async def on_enter(self):

        await self.session.say(
            WELCOME_MESSAGE,
            add_to_chat_ctx=False
        )

    async def on_exit(self):

        await self.supervisor.aclose()

    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage
    ):

        original_text = new_message.text_content or ""

        text = original_text.lower()

        text = re.sub(r"[^\w\s]", " ", text)
        text = " ".join(text.split())

        if not text:
            raise StopResponse()

        stop_commands = {
            "stop",
            "stop now",
            "please stop",
            "okay stop",
            "okay stop now",
            "stop speaking",
            "stop talking",
            "wait",
            "wait a second",
            "pause",
            "that s enough",
            "enough",
            "be quiet"
        }

        words = text.split()

        if (
            text in stop_commands
            or all(
                word in {"stop", "wait", "pause", "enough"}
                for word in words
            )
            or re.fullmatch(
                r"(?:i guess |okay |please )?"
                r"(?:that s enough|enough|stop|pause|wait)"
                r"(?: (?:enough|stop|pause|wait|please))*",
                text
            )
        ):

            self.session.interrupt()
            raise StopResponse()

        self.route_user_id = new_message.id
        self.selected_services = None

        services = await self.supervisor.route(
            query=original_text,
            previous_query=self.previous_query,
            previous_services=self.previous_services
        )

        if self.route_user_id != new_message.id:
            return

        self.selected_services = services

        if services is not None:

            self.previous_query = original_text
            self.previous_services = services

        else:

            self.previous_query = ""
            self.previous_services = []

        logger.info(
            "Selected services: %s",
            services
        )

    def select_tools(self, chat_ctx, tools):
        """Filter tools using the supervisor's decision."""

        latest_user_id = None

        for item in reversed(chat_ctx.items):

            if (
                isinstance(item, llm.ChatMessage)
                and item.role == "user"
            ):

                latest_user_id = item.id
                break

        if latest_user_id != self.route_user_id:
            return []

        allowed = set()

        services = self.selected_services or []

        if "gmail" in services:
            allowed.update(GMAIL_ALLOWED_TOOLS)

        if "notion" in services:
            allowed.update(NOTION_ALLOWED_TOOLS)

        if "web" in services:
            allowed.add("web_search")

        return [
            tool for tool in tools
            if tool.id in allowed
        ]

    def get_current_turn_calls(self, chat_ctx):
        """Find tools already called in the current turn."""

        calls = []

        for item in reversed(chat_ctx.items):

            if (
                isinstance(item, llm.ChatMessage)
                and item.role == "user"
            ):
                break

            if isinstance(item, llm.FunctionCall):
                calls.append(item.name)

        return calls

    async def llm_node(
        self,
        chat_ctx,
        tools,
        model_settings
    ):

        if self.selected_services is None:

            yield (
                "I'm having trouble processing your request. "
                "Please try again shortly."
            )

            return

        selected_tools = self.select_tools(
            chat_ctx,
            tools
        )

        called_tools = self.get_current_turn_calls(
            chat_ctx
        )

        if "web_search" in called_tools:

            selected_tools = [
                tool for tool in selected_tools
                if tool.id != "web_search"
            ]

        if model_settings.tool_choice == "none":
            selected_tools = []

        optimized_ctx = chat_ctx.copy().truncate(
            max_items=MAX_HISTORY_ITEMS
        )

        if called_tools and not selected_tools:

            optimized_ctx.add_message(
                role="system",
                content=(
                    "Answer using the available evidence. "
                    "Do not call another tool. "
                    "If information is insufficient, say so. "
                    "Keep the response concise."
                )
            )

        logger.info(
            "Selected tools: %s",
            [tool.id for tool in selected_tools]
        )

        chunks = []
        has_tool_calls = False

        try:

            async for chunk in Agent.default.llm_node(
                self,
                optimized_ctx,
                selected_tools,
                model_settings
            ):

                chunks.append(chunk)

                if isinstance(chunk, llm.ChatChunk):

                    if chunk.delta and chunk.delta.tool_calls:
                        has_tool_calls = True

        except APIError as e:

            logger.warning(
                "LLM generation failed: %s",
                type(e).__name__
            )

            yield (
                "I'm temporarily unable to process "
                "your request. Please try again shortly."
            )

            return

        for chunk in chunks:

            if has_tool_calls:

                if isinstance(chunk, llm.ChatChunk):

                    if chunk.delta:

                        filtered_delta = chunk.delta.model_copy(
                            update={"content": None}
                        )

                        chunk = chunk.model_copy(
                            update={"delta": filtered_delta}
                        )

                    yield chunk

            else:

                yield chunk
