from pathlib import Path

# Project Paths
# ============================================================
# .parents[0] → rag
#.parents[1] → src
#.parents[2] → HelpDesk

# Project root:
# HelpDesk/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Knowledge Base
KB_PATH = PROJECT_ROOT / "data" / "knowledge_base"


# RAG Configuration
# ============================================================

# Local embedding model.

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# Chunking 
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50

TOP_K = 5

# Chroma 
COLLECTION_NAME = "helpdesk_knowledge_base"
CHROMA_PATH = PROJECT_ROOT / "data" / "chroma"


# ============================================================
# Supported Knowledge Base Categories
# ============================================================

KB_CATEGORIES = {
    "it",
    "hr",
}