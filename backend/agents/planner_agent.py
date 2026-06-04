# agents/planner_agent.py

def create_plan(question):
    """
    Simple deterministic planner.
    No LLM.
    """

    plan = f"Retrieve information needed to answer: {question}"

    print("\n[PLANNER] Generated Plan:")
    print(plan)

    return plan