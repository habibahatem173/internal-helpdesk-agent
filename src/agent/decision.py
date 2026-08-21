from src.agent.AgentState import AgentState


THRESHOLD, MAX_ITERS = 0.8, 3

def decision(state: AgentState):
    if state["quality_score"] >= THRESHOLD:
        return "Approved"
    
    if state["iteration"] >= MAX_ITERS:
        print("   \u26A0\uFE0F  Max iterations hit -> approving best-effort (quality below threshold).")
        return "Approved"
    
    if(state["security_flag"] == False and state["decision_flag"] == True):
        print("Decision: Approved")
        return "Approved"
    
    if (state["security_flag"] == True or state["decision_flag"] == False):
        print("Decision: Rejected")
        return "Rejected"
    
    return "retry"