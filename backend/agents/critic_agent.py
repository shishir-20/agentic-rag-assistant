# agents/critic_agent.py

def review_answer(question, answer, context):
    """
    Simple critic.
    Rejects obvious contradictions.
    """

    if not answer:
        print("\n[CRITIC] Verdict: no")
        return "no"

    answer_lower = answer.lower()
    context_lower = context.lower()

    # If answer says something is NOT present
    # but context clearly contains it → reject
    if "does not" in answer_lower:
        if "privacy" in answer_lower and "privacy" in context_lower:
            print("\n[CRITIC] Contradiction detected")
            return "no"

        if "health" in answer_lower and "health" in context_lower:
            print("\n[CRITIC] Contradiction detected")
            return "no"

    print("\n[CRITIC] Verdict: yes")

    return "yes"