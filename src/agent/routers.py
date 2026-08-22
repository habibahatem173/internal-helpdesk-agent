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