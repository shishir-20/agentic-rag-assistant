# retrieval/reranker.py

from sentence_transformers import CrossEncoder


# Strong reranker model
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank(query, documents, top_k=5):
    """
    Rerank retrieved documents by relevance.
    """

    if not documents:
        return []

    pairs = [
        (query, doc.page_content[:1000])
        for doc in documents
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True
    )

    reranked_docs = [doc for doc, _ in ranked[:top_k]]

    return reranked_docs