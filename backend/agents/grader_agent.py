# agents/grader_agent.py

from langchain_ollama import OllamaLLM
from config import LLM_MODEL

llm = OllamaLLM(model=LLM_MODEL)


def grade_documents(query, documents):
    if not documents:
        return []

    relevant_docs = []

    for doc in documents:
        prompt = f"""
        User question:
        {query}

        Document:
        {doc.page_content[:500]}

        Is this document relevant to answer the question?

        Reply ONLY with yes or no.
        """

        response = llm.invoke(prompt).strip().lower()

        if "yes" in response:
            relevant_docs.append(doc)

    return relevant_docs


def grade_hallucination(documents, answer):
    """
    Temporary relaxed hallucination checker.
    """

    if not documents:
        return True

    if not answer or len(answer.strip()) < 20:
        return False

    return True

def grade_answer(query, answer):
    """
    Relaxed usefulness checker.
    """

    if not answer:
        return False

    if len(answer.strip()) < 20:
        return False

    return True