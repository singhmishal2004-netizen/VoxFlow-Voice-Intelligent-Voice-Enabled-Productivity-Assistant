import os
from dotenv import load_dotenv

load_dotenv()


# ==============================
# LIVEKIT CONFIGURATION
# ==============================

LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")


# ==============================
# API KEYS
# ==============================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")


# ==============================
# GMAIL OAUTH CONFIGURATION
# ==============================

GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET")
GMAIL_AUTH_URI = os.getenv("GMAIL_AUTH_URI")
GMAIL_TOKEN_URI = os.getenv("GMAIL_TOKEN_URI")
GMAIL_REFRESH_TOKEN = os.getenv("GMAIL_REFRESH_TOKEN")

GMAIL_MCP_URL = "https://gmailmcp.googleapis.com/mcp/v1self"

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]

GMAIL_ALLOWED_TOOLS = [
    "search_threads",
    "get_message",
    "get_thread"
]

GMAIL_CLIENT_CONFIG = {
    "installed": {
        "client_id": GMAIL_CLIENT_ID,
        "client_secret": GMAIL_CLIENT_SECRET,
        "auth_uri": GMAIL_AUTH_URI,
        "token_uri": GMAIL_TOKEN_URI,
        "redirect_uris": ["http://localhost"]
    }
}


# ==============================
# MODEL CONFIGURATION
# ==============================

LLM_MODEL = "openai/gpt-oss-120b"

STT_MODEL = "deepgram/nova-3"
STT_LANGUAGE = "en-IN"
STT_KEYTERMS = [
    "Agentic AI",
    "Artificial Intelligence",
    "LangChain",
    "LangGraph",
    "LiveKit",
    "VoxFlow",
    "Tavily",
    "Groq",
    "Notion",
    "Gmail",
    "MCP",
    "RAG",
    "LLMOps"
]

TTS_MODEL = "cartesia/sonic-3"
TTS_VOICE = "9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"

AGENT_NAME = "VoxFlow"
TEMPERATURE = 0.2

# Token optimization
MAX_COMPLETION_TOKENS = 512
REASONING_EFFORT = "low"
MAX_HISTORY_ITEMS = 8

# Supervisor configuration

SUPERVISOR_MODEL = "openai/gpt-oss-20b"
SUPERVISOR_TEMPERATURE = 0
SUPERVISOR_MAX_TOKENS = 256
SUPERVISOR_REASONING_EFFORT = "low"
SUPERVISOR_TIMEOUT = 5.0

# LLM fallback configuration

FALLBACK_LLM_MODEL = "qwen/qwen3.8-27b"
FALLBACK_REASONING_EFFORT = "none"
LLM_ATTEMPT_TIMEOUT = 10.0
LLM_MAX_RETRIES = 0

# Tavily search configuration

MAX_SEARCH_RESULTS = 2
MAX_CONTENT_LENGTH = 400
SEARCH_DEPTH = "basic"
SEARCH_TIMEOUT = 15

# Voice pipeline configuration

MAX_TOOL_STEPS = 2

ALLOW_INTERRUPTIONS = True

MIN_ENDPOINTING_DELAY = 0.5
MAX_ENDPOINTING_DELAY = 3.0

PREEMPTIVE_GENERATION = False

# Notion MCP configuration

NOTION_ALLOWED_TOOLS = [
    "API-post-search",
    "API-retrieve-a-page",
    "API-get-block-children",
    "API-retrieve-page-markdown"
]

MCP_TIMEOUT = 30
MAX_MCP_RESULT_CHARS = 2000

# ==============================
# CONFIGURATION VALIDATION
# ==============================

def validate_config():
    required_keys = {
        "LIVEKIT_URL": LIVEKIT_URL,
        "LIVEKIT_API_KEY": LIVEKIT_API_KEY,
        "LIVEKIT_API_SECRET": LIVEKIT_API_SECRET,
        "GROQ_API_KEY": GROQ_API_KEY
    }

    for key, value in required_keys.items():
        if not value or not value.strip():
            raise ValueError(f"Missing environment variable: {key}")