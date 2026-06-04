# agents/retriever_agent.py

from retrieval.hybrid_retriever import hybrid_search


def retrieve_docs(query, top_k=3):
    """
    Hybrid retrieval with cleaner top results
    """

    results = hybrid_search(query)

    if not results:
        return []

    results = results[:top_k]

    print(f"\n[RETRIEVER] Query: {query}")
    print("\nRetrieved Documents:\n")

    for i, doc in enumerate(results):
        title = doc.metadata.get("title", "Unknown")

        print(f"Document {i+1}: [{title}]")
        print(doc.page_content[:400])
        print("-" * 50)

    return results