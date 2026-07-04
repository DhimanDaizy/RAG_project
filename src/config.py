import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Directories
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploaded_docs"
VECTOR_DB_DIR = BASE_DIR / "vectorstore"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
VECTOR_DB_DIR.mkdir(exist_ok=True)

# API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Embedding Model
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# LLM Model
LLM_MODEL = "llama-3.3-70b-versatile"

# Text Splitter Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Retrieval Settings
TOP_K = 4