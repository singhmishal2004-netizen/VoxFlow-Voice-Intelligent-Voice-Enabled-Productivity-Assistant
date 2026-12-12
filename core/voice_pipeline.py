from livekit.agents import AgentSession
from livekit.plugins import silero

from core.models import get_llm, get_stt, get_tts

from core.config import (
    MAX_TOOL_STEPS,
    ALLOW_INTERRUPTIONS,
    MIN_ENDPOINTING_DELAY,
    MAX_ENDPOINTING_DELAY,
    PREEMPTIVE_GENERATION
)


def create_session() -> AgentSession:
    """Create and configure the VoxFlow voice session."""

    session = AgentSession(

        # AI models
        stt=get_stt(),
        llm=get_llm(),
        tts=get_tts(),

        # Voice activity detection
        vad=silero.VAD.load(),

        # Limit repeated tool execution
        max_tool_steps=MAX_TOOL_STEPS,

        # Voice conversation management
        turn_handling={

            "turn_detection": "vad",

            "interruption": {
                "enabled": ALLOW_INTERRUPTIONS,
                "mode": "vad"
            },

            "endpointing": {
                "mode": "fixed",
                "min_delay": MIN_ENDPOINTING_DELAY,
                "max_delay": MAX_ENDPOINTING_DELAY
            },

            "preemptive_generation": {
                "enabled": PREEMPTIVE_GENERATION
            }
        }
    )

    return session