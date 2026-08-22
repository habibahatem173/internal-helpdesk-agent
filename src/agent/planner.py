from src.agent.AgentState import AgentState

def planner(state: AgentState):
    it = state["iteration"] + 1
    print(f"\U0001F4CB Planner -> iteration = {it}")
    return {"iteration": it}