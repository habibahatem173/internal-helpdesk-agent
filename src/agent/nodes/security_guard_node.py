from src.agent.state import AgentState, Draft
from src.security.security_guard import run_security_guard
from src.agent.llm import get_llm

def security_guard(state: AgentState):
    # llm = get_llm()

    # if state["iteration"] <= 1:
    #     securityGuardResult = run_security_guard(state['findings'], llm)
    
    # if securityGuardResult.blocked:
    #     print(f"\U0001F6AB Security Guard -> Blocked due to: {securityGuardResult.block_reason}")
    #     return {"security_status": "Blocked"}
    # else:
    #     print(f"\U0001F6E1 Security Guard -> Passed")
    #     return {"security_status": "Approved"}
    if state.get("iteration", 1) > 1:
        print("🛡 Security Guard -> Skipped (Already checked in Iteration 1)")
        return {"security_status": "Approved"}

    llm = get_llm()
    securityGuardResult = run_security_guard(state['findings'], llm)
    
    if securityGuardResult.blocked:
        print(f"🚫 Security Guard -> Blocked due to: {securityGuardResult.block_reason}")
        return {"security_status": "Blocked"}
    else:
        print("🛡 Security Guard -> Passed")
        return {"security_status": "Approved"}