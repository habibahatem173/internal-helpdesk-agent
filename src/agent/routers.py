from src.agent.state import AgentState


THRESHOLD, MAX_ITERS = 0.8, 3

def decision(state: AgentState):
    if state["quality_score"] >= THRESHOLD:
        return "Approved"
    
    if state["iteration"] >= MAX_ITERS:
        print("   \u26A0\uFE0F  Max iterations hit -> approving best-effort (quality below threshold).")
        return "Approved"
    
    return "Retry"


def route_after_security_guard(state: AgentState) -> str:
    return state["security_status"] 

def route_after_human_approval(state: AgentState) -> str:
    if state["decision_flag"]:
        print("\u2705  Human approval granted -> approving draft.")
        return "Approved"
    else:
        print("\u26A0\uFE0F  Human approval denied -> retrying draft.")
        return "Retry"

def route_after_allow_list(state: AgentState) -> str:
    return state["security_status"]