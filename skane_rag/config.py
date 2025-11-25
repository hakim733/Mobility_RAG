import os
from pathlib import Path

# Get the base directory (skane_rag folder)
BASE_DIR = Path(__file__).parent.absolute()

# Configuration
DATA_PATH = os.path.join(BASE_DIR, "data", "raw_documents")
VECTOR_DB_PATH = os.path.join(BASE_DIR, "models", "chroma_db")
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
MODEL_NAME = "all-MiniLM-L6-v2"
LLM_MODEL = "llama3"  # For Ollama

# Metadata keys
METADATA_KEYS = ["source", "page", "chapter", "doc_type"]
