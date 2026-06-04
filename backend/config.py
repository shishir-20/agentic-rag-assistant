# config.py

# Document chunking
CHUNK_SIZE = 300       # bigger chunks = more context per retrieval
CHUNK_OVERLAP = 50

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Vector database
CHROMA_DB_DIR = "data/chroma_db"

# Supported docs
SUPPORTED_EXTENSIONS = [".pdf", ".docx"]

# LLM — upgrade from 1b to 3b for much better answers
# Run: ollama pull llama3.2:3b
LLM_MODEL = "llama3.2:3b"

# Retrieval
TOP_K_RESULTS = 5

# Agents
MAX_RETRIES = 2