# ingestion/chunker.py

from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_document(document):
    """
    Chunking using config values.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_documents([document])

    print(f"[chunker] ✅ {len(chunks)} chunks created (size={CHUNK_SIZE})")

    return chunks