# retrieval/bm25_retriever.py

import re
from rank_bm25 import BM25Okapi
from vectorstore.db import load_vector_store
from langchain_core.documents import Document


def tokenize(text):
    """
    Better tokenizer for BM25
    Removes punctuation
    """

    text = text.lower()

    text = re.sub(r"[^\w\s]", " ", text)

    return text.split()


def bm25_search(query, top_k=5):
    """
    BM25 keyword retrieval
    """

    vector_db = load_vector_store()

    docs = vector_db.get()

    texts = docs["documents"]
    metadatas = docs["metadatas"]

    if not texts:
        return []

    tokenized_docs = [tokenize(doc) for doc in texts]

    bm25 = BM25Okapi(tokenized_docs)

    tokenized_query = tokenize(query)

    scores = bm25.get_scores(tokenized_query)

    ranked = sorted(
        zip(texts, metadatas, scores),
        key=lambda x: x[2],
        reverse=True
    )[:top_k]

    results = []

    for text, metadata, score in ranked:
        results.append(
            Document(
                page_content=text,
                metadata=metadata
            )
        )

    return results