# retrieval/hybrid_retriever.py

from retrieval.bm25_retriever import bm25_search
from retrieval.reranker import rerank
from vectorstore.db import load_vector_store
from config import TOP_K_RESULTS


def hybrid_search(query):
    """
    Production-style hybrid retrieval:
    Vector + BM25 + exact-match boosting + reranking
    """

    vector_db = load_vector_store()

    query_lower = query.lower()

    # 1. semantic search
    vector_results = vector_db.similarity_search(
        query=query,
        k=TOP_K_RESULTS
    )

    # 2. keyword search
    bm25_results = bm25_search(
        query=query,
        top_k=TOP_K_RESULTS
    )

    # 3. merge
    combined = vector_results + bm25_results

    # 4. deduplicate
    unique_docs = []
    seen = set()

    for doc in combined:
        content_hash = hash(doc.page_content[:300])

        if content_hash not in seen:
            seen.add(content_hash)
            unique_docs.append(doc)

    # 5. exact keyword boosting
    boosted_docs = []

    for doc in unique_docs:
        content = doc.page_content.lower()

        score = 0

        # exact phrase match
        if query_lower in content:
            score += 5

        # token overlap
        query_tokens = query_lower.split()

        for token in query_tokens:
            if token in content:
                score += 1

        boosted_docs.append((score, doc))

    # sort boosted first
    boosted_docs.sort(key=lambda x: x[0], reverse=True)

    sorted_docs = [doc for _, doc in boosted_docs]

    # 6. rerank top candidates
    reranked_docs = rerank(
        query=query,
        documents=sorted_docs[:10],
        top_k=TOP_K_RESULTS
    )

    return reranked_docs