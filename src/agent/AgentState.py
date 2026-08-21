from typing import TypedDict, List, Dict

class AgentState(TypedDict):
    # goal: str
    request: str
    iteration: int
    classification: str
    context: str
    # completed_tasks: List[str]
    draft: Dict
    # sources: List[str] #######
    quality_score: float
    critique: List[str]          # <-- gaps from the last Critic pass; feeds back into Planner
    report: Dict       ######     # <-- final validated Pydantic model (as dict)