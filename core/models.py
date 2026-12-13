from livekit.agents import inference, llm
from livekit.plugins import groq

from core.config import (
    GROQ_API_KEY,
    FALLBACK_LLM_MODEL,
    FALLBACK_REASONING_EFFORT,
    LLM_ATTEMPT_TIMEOUT,
    LLM_MAX_RETRIES,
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
    primary_llm = groq.LLM(
        api_key=GROQ_API_KEY,
        model=LLM_MODEL,
        temperature=TEMPERATURE,
        max_completion_tokens=MAX_COMPLETION_TOKENS,
        reasoning_effort=REASONING_EFFORT
    )

    fallback_llm = groq.LLM(
        api_key=GROQ_API_KEY,
        model=FALLBACK_LLM_MODEL,
        temperature=TEMPERATURE,
        max_completion_tokens=MAX_COMPLETION_TOKENS,
        reasoning_effort=FALLBACK_REASONING_EFFORT
    )

    return llm.FallbackAdapter(
        llm=[
            primary_llm,
            fallback_llm
        ],
        attempt_timeout=LLM_ATTEMPT_TIMEOUT,
        max_retry_per_llm=LLM_MAX_RETRIES,
        retry_on_chunk_sent=False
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