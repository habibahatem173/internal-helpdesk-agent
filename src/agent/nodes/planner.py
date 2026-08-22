from src.agent.state import AgentState
from src.agent.llm import get_llm

def planner(state: AgentState):
    llm = get_llm()
    current_iter = state.get("iteration", 0) + 1
    feedback = state.get("critique", "")  

    system_prompt = (
        "You are a search query optimizer for an internal helpdesk knowledge base. "
        "Formulate a concise, targeted semantic search query focusing on technical terms, policy names, or action items."
    )

    user_content = (
        f"Domain Category: {state.get('classification')}\n"
        f"Employee Request: {state['request']}"
    )

    if feedback:
        user_content += f"\n\nPrevious draft was rejected with feedback: {feedback}\nRefine the search query to address this gap."

    messages = [
        ("system", system_prompt),
        ("user", user_content)
    ]

    optimized_query = llm.invoke(messages).content.strip()
    print(f"🧠 Planner (Iter {current_iter}) -> Query: {optimized_query}")

    return {
        "search_query": optimized_query,
        "iteration": current_iter
    }