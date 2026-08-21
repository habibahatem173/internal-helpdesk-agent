from typing import TypedDict, List, Dict

class AgentState(TypedDict):
    # goal: str
    request: str
    iteration: int
    classification: str
    # completed_tasks: List[str]
    draft: Dict
    # sources: List[str] #######
    quality_score: float
    findings: str
    security_flag: bool
    decision_flag: bool
    critique: List[str]          # <-- gaps from the last Critic pass; feeds back into Planner
    report: Dict       ######     # <-- final validated Pydantic model (as dict)