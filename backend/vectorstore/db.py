from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config import EMBEDDING_MODEL, CHROMA_DB_DIR
import os

embedding_model = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL
)

_vector_store = None


def _get_or_create() -> Chroma:
    """Always return a valid Chroma instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = Chroma(
            persist_directory=CHROMA_DB_DIR,
            embedding_function=embedding_model
        )
    return _vector_store


def create_vector_store(documents):
    """
    Used by main.py CLI ingest.
    ADDS documents to existing store (does not wipe).
    """
    global _vector_store

    db = _get_or_create()

    texts = [d.page_content for d in documents]
    metadatas = [d.metadata for d in documents]
    db.add_texts(texts=texts, metadatas=metadatas)

    _vector_store = db
    print(f"[vectorstore] ✅ Added {len(documents)} chunks")
    return db


def load_vector_store() -> Chroma:
    """Load existing vector store."""
    return _get_or_create()


def get_vector_store() -> Chroma:
    """Alias for load_vector_store."""
    return _get_or_create()


def clear_vector_store():
    """Wipe entire collection."""
    global _vector_store
    db = _get_or_create()
    db.delete_collection()
    _vector_store = None
    print("[vectorstore] ✅ Collection cleared")