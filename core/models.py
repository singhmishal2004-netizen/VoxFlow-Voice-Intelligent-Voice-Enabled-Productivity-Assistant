from livekit.agents import inference
from livekit.plugins import groq

from core.config import (
    LLM_MODEL,
    STT_MODEL,
    STT_LANGUAGE,
    STT_KEYTERMS,
    TTS_MODEL,
    TTS_VOICE,
    TEMPERATURE,
    MAX_COMPLETION_TOKENS,
    REASONING_EFFORT
)


def get_llm():
    """Initialize Groq LLM with token optimization."""
    return groq.LLM(
        model=LLM_MODEL,
        temperature=TEMPERATURE,
        max_completion_tokens=MAX_COMPLETION_TOKENS,
        reasoning_effort=REASONING_EFFORT
    )


def get_stt():
    """Initialize speech recognition with keyterm prompting."""
    return inference.STT(
        model=STT_MODEL,
        language=STT_LANGUAGE,
        extra_kwargs={
            "keyterm": STT_KEYTERMS
        }
    )


def get_tts():
    """Initialize LiveKit text-to-speech model."""
    return inference.TTS(
        model=TTS_MODEL,
        voice=TTS_VOICE
    )