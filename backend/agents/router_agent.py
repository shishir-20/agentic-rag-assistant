# agents/router_agent.py

import re
from agents.llm import llm


def route_question(question: str) -> str:
    """
    LLM-powered router with regex fallback.
    Routes: calculator | memory | web | retrieve
    """

    q = question.lower().strip()

    # ── Fast path: pure math expression ───────────────────────────
    if re.match(r"^[\d\s\+\-\*\/\%\(\)\.]+$", q):
        print(f"\n[ROUTER] Question: '{question[:60]}' → Decision: calculator")
        return "calculator"

    # ── LLM routing ────────────────────────────────────────────────
    prompt = f"""You are a routing assistant. Classify the question into exactly one category.

Categories:
- memory     : asking about previous conversation, what was said before, user's name, past questions
- web        : current events, news, people not in documents, real-world facts, famous people, companies
- retrieve   : questions about uploaded documents, study notes, legal articles, technical topics
- calculator : math expressions only

Question: "{question}"

Rules:
- Reply with ONLY one word: memory, web, retrieve, or calculator
- If the answer might be in uploaded documents, choose retrieve
- If about a real person, company, or current event not likely in documents, choose web
- Never explain your answer

Answer:"""

    try:
        decision = llm.invoke(prompt).strip().lower()

        for route in ["calculator", "memory", "web", "retrieve"]:
            if route in decision:
                print(f"\n[ROUTER] Question: '{question[:60]}' → Decision: {route} (LLM)")
                return route

        return _rule_based_route(q)

    except Exception as e:
        print(f"[ROUTER] LLM routing failed: {e}. Using rules.")
        return _rule_based_route(q)


def _rule_based_route(q: str) -> str:
    """Fallback rule-based routing."""

    memory_phrases = [
        "what is my name", "who am i", "what did i say",
        "what did i ask", "previous question", "earlier",
        "do you remember", "our conversation", "yesterday",
        "continue from", "last time", "what were we",
    ]
    if any(phrase in q for phrase in memory_phrases):
        decision = "memory"

    elif any(word in q for word in [
        "latest", "current", "today", "news", "2024", "2025", "2026",
        "prime minister", "president", "ceo", "founded", "who is",
        "who was", "elon", "virat", "openai", "google", "microsoft",
        "stock", "weather", "winner", "who won",
    ]):
        decision = "web"

    else:
        decision = "retrieve"

    print(f"\n[ROUTER] Question: '{q[:60]}' → Decision: {decision} (rules)")
    return decision