from src.agent.state import AgentState
from src.security.allow_list import check_allow_list

def security_allow_list(state: AgentState):

    allow_list_result = check_allow_list(
        draft=state['draft'],
        verified_requester_email = state.get('employee_email') or state.get('user_email') or "employee@company.com"
    )

    if not allow_list_result.allowed:
        print(f"\U0001F6AB Security Allow List -> Blocked due to: {allow_list_result.reason}")
        return {"security_status": "Blocked"}
    else:
        print(f"\U0001F6E1 Security Allow List -> Passed")
        return {"security_status": "Approved"}