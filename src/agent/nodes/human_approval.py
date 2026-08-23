from langgraph.types import interrupt
from src.agent.state import AgentState

def human_approval(state: AgentState):
    draft_obj = state.get('draft')
    draft_data = draft_obj.model_dump() if hasattr(draft_obj, "model_dump") else draft_obj
    human_response = interrupt(draft_data)

    # 3. Resume execution using data returned from the human
    decision = human_response.get("approved", False) if isinstance(human_response, dict) else bool(human_response)
    
    return {
        "decision_flag": decision,
        "human_approved": decision,
        "approval_comments": human_response.get("feedback", "") if isinstance(human_response, dict) else ""
    }