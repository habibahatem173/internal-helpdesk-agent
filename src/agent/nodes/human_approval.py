from langgraph.types import interrupt
from src.agent.state import AgentState

def human_approval(state: AgentState):

    human_response = interrupt(state['draft'])

    # 3. Resume execution using data returned from the human
    decision = human_response.get("approved", False)
    
    return {
        "decision_flag": decision,
        "critic": human_response.get("feedback", "")
    }