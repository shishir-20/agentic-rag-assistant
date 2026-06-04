# agents/supervisor_agent.py

from agents.router_agent import route_question
from agents.planner_agent import create_plan
from agents.retriever_agent import retrieve_docs
from agents.writer_agent import write_answer
from agents.critic_agent import review_answer
from agents.web_search_agent import web_search
from agents.decomposer_agent import decompose_question
from agents.rewriter_agent import rewrite_question
from agents.llm import llm
from memory.persistent_memory import get_recent_context, save_message
from memory.conversation_memory import memory as conv_memory


def run_supervisor(question):

    # ── Fix spelling first ─────────────────────────────────────────
    question = _fix_spelling(question)

    print("\n" + "=" * 60)
    print("[SUPERVISOR] Starting")
    print("=" * 60)

    route = route_question(question)

    # ── CALCULATOR ─────────────────────────────────────────────────
    if route == "calculator":
        import re
        expr = re.sub(r"[^0-9+\-*/.() %]", "", question).strip()
        try:
            result = eval(expr)
            answer = f"The result of **{expr}** = **{result}**"
        except Exception:
            answer = "Could not calculate. Please write it as: 245 * 89"
        _save(question, answer)
        return {"answer": answer, "status": "success"}

    # ── MEMORY ─────────────────────────────────────────────────────
    elif route == "memory":
        print("[SUPERVISOR] Memory route")
        history = get_recent_context(limit=10)
        if not history:
            answer = "I don't have any previous conversation history yet."
        else:
            answer = write_answer(question=question, plan="memory", context=history)
        _save(question, answer)
        return {"answer": answer, "status": "success"}

    # ── WEB SEARCH ─────────────────────────────────────────────────
    elif route == "web":
        print("[SUPERVISOR] Web search route")
        docs = web_search(question)

        if not docs:
            print("[SUPERVISOR] Web empty, trying retrieval fallback")
            docs = retrieve_docs(question, top_k=5)

        if not docs:
            answer = "I couldn't find information about that. Please try rephrasing."
            _save(question, answer)
            return {"answer": answer, "status": "failed"}

        context = "\n\n".join([d.page_content[:600] for d in docs])
        answer = write_answer(question=question, plan="web search", context=context)
        _save(question, answer)
        return {"answer": answer, "status": "success"}

    # ── DOCUMENT RETRIEVAL ─────────────────────────────────────────
    else:
        print("[SUPERVISOR] Retrieval route")

        # Rewrite vague follow-up questions using conversation context
        recent = conv_memory.get_context()
        if recent and any(phrase in question.lower() for phrase in [
            "tell me more", "explain more", "elaborate",
            "continue", "what about", "and what", "previous"
        ]):
            rewritten = rewrite_question(question, context=recent)
            print(f"[SUPERVISOR] Rewritten: '{rewritten}'")
            search_question = rewritten
        else:
            search_question = question

        # Decompose into sub-questions
        sub_questions = decompose_question(search_question)
        if search_question not in sub_questions:
            sub_questions.insert(0, search_question)

        # Retrieve docs for all sub-questions
        all_docs = []
        seen = set()
        for sub_q in sub_questions:
            docs = retrieve_docs(sub_q, top_k=5)
            for doc in docs:
                key = doc.page_content[:200]
                if key not in seen:
                    seen.add(key)
                    all_docs.append(doc)

        # ── Retrieval → Web fallback ────────────────────────────────
        if not all_docs:
            print("[SUPERVISOR] No docs found — falling back to web search")
            web_docs = web_search(question)
            if web_docs:
                context = "\n\n".join([d.page_content[:600] for d in web_docs])
                answer = write_answer(question=question, plan="web fallback", context=context)
                _save(question, answer)
                return {"answer": answer, "status": "success"}
            else:
                answer = "No relevant information found in documents or web. Please upload a relevant PDF."
                _save(question, answer)
                return {"answer": answer, "status": "failed"}

        # Build context with conversation history for multi-turn
        history_block = f"Recent conversation:\n{recent}\n\n" if recent else ""
        doc_block = "\n\n".join([d.page_content[:500] for d in all_docs[:6]])
        context = history_block + doc_block

        # Writer with retry
        answer = None
        for attempt in range(2):
            print(f"[SUPERVISOR] Attempt {attempt + 1}")
            answer = write_answer(
                question=question,
                plan="retrieval",
                context=context
            )
            verdict = review_answer(question=question, answer=answer, context=doc_block)
            if verdict == "yes":
                print("[SUPERVISOR] ✅ Approved")
                break
            print("[SUPERVISOR] Retrying...")

        _save(question, answer)
        return {"answer": answer, "status": "success"}


def _save(question: str, answer: str):
    """Save to both memory systems."""
    try:
        save_message("user", question)
        save_message("assistant", answer)
    except Exception as e:
        print(f"[memory] Persistent save failed: {e}")
    try:
        conv_memory.add_user_message(question)
        conv_memory.add_ai_message(answer)
    except Exception as e:
        print(f"[memory] Conv save failed: {e}")


def _fix_spelling(question: str) -> str:
    """Fix spelling mistakes in question before processing."""
    prompt = f"""Fix any spelling mistakes in this question.
Return ONLY the corrected question, nothing else.
Do not change the meaning or rephrase it.

Question: "{question}"

Corrected:"""
    try:
        fixed = llm.invoke(prompt).strip().strip('"\'')
        if len(fixed) > 5:
            if fixed.lower() != question.lower():
                print(f"[SPELLING] '{question}' → '{fixed}'")
            return fixed
        return question
    except Exception:
        return question