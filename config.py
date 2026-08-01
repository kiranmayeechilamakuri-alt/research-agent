import os
from dotenv import load_dotenv
from utils.logger import logger
DOWNLOAD_TARGET = 20

load_dotenv()

# Gemini API
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
# GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)
PDF_DIR = os.path.join(os.path.dirname(__file__), "data", "pdfs")
VECTORDB_DIR = os.path.join(os.path.dirname(__file__), "data", "vectordb")

os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(VECTORDB_DIR, exist_ok=True)

# Embedding model (local, free, runs on CPU)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chunking
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# How many papers to fetch per query by default
DEFAULT_MAX_PAPERS = 5
# logger.info("API Key starts with:", GEMINI_API_KEY[:8])
logger.info(f"Groq API Key starts with: {GROQ_API_KEY[:8]}")
# --------------------------------------------------
# Development Settings
# --------------------------------------------------

# True  -> One Gemini call (fast)
# False -> Multi-agent paper generation
# FAST_PAPER_GENERATION = True

MOCK_MODE = False



# ------------------------------------------------

SEMANTIC_API_KEY = os.getenv(
     "SEMANTIC_API_KEY",
     ""
 )

CORE_API_KEY = os.getenv(
    "CORE_API_KEY",
    ""
)

OPENALEX_EMAIL = os.getenv(
    "OPENALEX_EMAIL",
    ""
)