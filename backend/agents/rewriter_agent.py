# agents/rewriter_agent.py

from agents.llm import llm


def rewrite_question(question: str, context: str = "") -> str:
    """
    Rewrites vague follow-up questions into specific ones
    using conversation history for context.
    """

    if not context:
        return question

    prompt = f"""You are a question rewriter. 
    
Conversation history:
{context}

Current question: "{question}"

Rewrite the current question to be specific and complete,
using the conversation history to understand what the user means.

Rules:
- Return ONLY the rewritten question
- Make it specific enough for document search
- Do not add explanation
- Keep it as a question

Rewritten question:"""

    try:
        rewritten = llm.invoke(prompt).strip()
        # Clean up quotes if LLM adds them
        rewritten = rewritten.strip('"\'')
        if len(rewritten) > 10:
            return rewritten
        return question
    except Exception:
        return question