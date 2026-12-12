import re
from datetime import date

from livekit.agents import Agent, llm
from livekit.agents.llm import StopResponse

from agents.prompts import SYSTEM_PROMPT, WELCOME_MESSAGE
from tools.search_tools import web_search
from tools.notion_tools import create_notion_toolset
from core.config import MAX_HISTORY_ITEMS


class VoxFlowAgent(Agent):

    def __init__(self):

        current_date = date.today().isoformat()

        notion_toolset = create_notion_toolset()

        super().__init__(
            instructions=(
                f"{SYSTEM_PROMPT}\n"
                f"Current date: {current_date}"
            ),
            tools=[
                web_search,
                notion_toolset
            ]
        )

    async def on_enter(self):
        """Welcome message without consuming LLM tokens."""

        await self.session.say(
            WELCOME_MESSAGE,
            add_to_chat_ctx=False
        )

    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage
    ):
        """Handle interruption commands without LLM inference."""

        text = (new_message.text_content or "").lower()

        # Normalize punctuation and whitespace
        text = re.sub(r"[^\w\s]", " ", text)
        text = " ".join(text.split())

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

        if not words:
            raise StopResponse()

        if (
            text in stop_commands
            or all(
                word in {"stop", "wait", "pause"}
                for word in words
            )
        ):
            self.session.interrupt()

            raise StopResponse()

    async def llm_node(
        self,
        chat_ctx,
        tools,
        model_settings
    ):
        """Optimize context and suppress tool narration."""

        # Limit the context sent to the LLM
        optimized_ctx = chat_ctx.copy().truncate(
            max_items=MAX_HISTORY_ITEMS
        )

        chunks = []
        has_tool_calls = False

        async for chunk in Agent.default.llm_node(
            self,
            optimized_ctx,
            tools,
            model_settings
        ):
            chunks.append(chunk)

            if isinstance(chunk, llm.ChatChunk):
                if chunk.delta and chunk.delta.tool_calls:
                    has_tool_calls = True

        # Preserve tool calls but suppress intermediate speech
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