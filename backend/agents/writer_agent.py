# agents/writer_agent.py

from agents.llm import llm


def write_answer(question, plan, context):

    print("\n" + "=" * 60)
    print("[WRITER] Writing answer...")
    print("=" * 60)

    is_memory = context.strip().startswith("User:") or \
                context.strip().startswith("user:") or \
                context.strip().startswith("Recent conversation:")

    if is_memory:
        prompt = f"""Read the conversation history and answer directly.

Conversation:
{context}

Question: {question}

Answer:"""

    else:
        prompt = f"""You are a helpful assistant. Answer using ONLY the context below.

Context:
{context[:2000]}

Question: {question}

Rules:
- Answer directly and clearly
- Use bullet points for lists
- Give detailed answer minimum 5 sentences
- Only use information from context above
- If not found say: "I could not find that in the uploaded documents."
- Do not say "You asked..." or repeat the question

Answer:"""

    answer = llm.invoke(prompt).strip()

    # Clean artifacts
    import re
    answer = re.sub(r'^(answer|response|result)\s*:\s*', '', answer, flags=re.IGNORECASE).strip()

    print(f"\n[WRITER] Answer: {answer[:200]}")
    return answer