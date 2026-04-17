import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
CHROMA_PATH = os.getenv("CHROMA_PATH", "chroma_db")
UPLOAD_MAX_MB = max(1, int(os.getenv("UPLOAD_MAX_MB", "20")))
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if origin.strip()
]

# Number of chunks to retrieve for RAG (not exposed to the web client).
try:
    _retrieval_top_k = int(os.getenv("RETRIEVAL_TOP_K", "3"))
except ValueError:
    _retrieval_top_k = 3
RETRIEVAL_TOP_K = max(1, min(20, _retrieval_top_k))


def chroma_path_is_likely_ephemeral(path: str) -> bool:
    """Best-effort flag for paths that are often non-persistent on hosts."""
    raw = path.strip().lower()
    tmp = str(Path(tempfile.gettempdir()).resolve()).lower()
    return raw.startswith("/tmp") or raw.startswith("/var/tmp") or raw.startswith(tmp)
