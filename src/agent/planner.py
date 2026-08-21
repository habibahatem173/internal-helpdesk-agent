from src.agent.AgentState import AgentState

def planner(state: AgentState):
    it = state["iteration"] + 1
    return {"iteration": it}