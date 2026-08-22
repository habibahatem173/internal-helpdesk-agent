from typing import TypedDict, List
from src.rag.models import RetrievalResult
from pydantic import BaseModel, Field

class Draft(BaseModel):
        subject: str = Field(description="A concise and clear subject line for the email.")
        recipient: str = Field(description="The email address of the employee who submitted the request.")
        body: str = Field(description="The complete email message, including greeting, answer/policy, and sign-off. Formatted with line breaks for readability.")
        # confidence: float = Field(description="A score between 0.0 and 1.0 indicating how confident you are that the retrieved context fully answers the request.")


class AgentState(TypedDict):
        request: str
        iteration: int
        classification: str
        draft: Draft
        # completed_tasks: List[str]
        # sources: List[str] #######
        quality_score: float
        findings: List[RetrievalResult]
        security_status: str
        decision_flag: bool
        # critique: List[str]          # <-- gaps from the last Critic pass; feeds back into Planner
        # report: Dict       ######     # <-- final validated Pydantic model (as dict)
