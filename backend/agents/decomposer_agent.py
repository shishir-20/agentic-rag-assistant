# agents/decomposer_agent.py

from agents.llm import llm


def decompose_question(question: str) -> list:
    """
    LLM-powered decomposer.
    Breaks complex questions into focused sub-questions.
    """

    # Simple questions don't need decomposition
    simple_triggers = ["what is", "define", "who is", "when was", "where is"]
    q = question.lower().strip()

    if any(q.startswith(t) for t in simple_triggers) and len(question) < 60:
        print(f"\n[DECOMPOSER] Simple question — no decomposition needed")
        print(f" - {question}")
        return [question]

    # Use LLM to decompose
    prompt = f"""Break this question into 2-3 focused sub-questions for document retrieval.

Question: "{question}"

Rules:
- Write one sub-question per line
- Each sub-question should be specific and searchable
- Do not number them
- Do not add explanation
- If the question is already simple, just return the original question

Sub-questions:"""

    try:
        result = llm.invoke(prompt).strip()

        # Parse lines into list
        lines = [
            line.strip().lstrip("-•*").strip()
            for line in result.split("\n")
            if line.strip() and len(line.strip()) > 10
        ]

        # Filter out non-questions and limit to 3
        sub_questions = [l for l in lines if len(l) > 10][:3]

        # Always include original question
        if question not in sub_questions:
            sub_questions.insert(0, question)

        # Remove duplicates
        seen = set()
        final = []
        for sq in sub_questions:
            if sq.lower() not in seen:
                seen.add(sq.lower())
                final.append(sq)

        print(f"\n[DECOMPOSER] Sub-questions:")
        for sq in final:
            print(f" - {sq}")

        return final

    except Exception as e:
        print(f"[DECOMPOSER] Failed: {e}. Using original question.")
        print(f" - {question}")
        return [question]