from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_NAME = "qwen2.5:3b"

OLLAMA_URL = "http://localhost:11434"

EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

DOCUMENT_DIR = BASE_DIR / "data/documents"
VECTOR_STORE_DIR = BASE_DIR / "vector_store"

DATABASE_PATH = (
    BASE_DIR / "data/database/transactions.db"
)

CHUNK_SIZE = 500
CHUNK_OVERLAP = 75

TOP_K = 5
TEMPERATURE = 0.0
CONTEXT_LENGTH = 4096
