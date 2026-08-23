from typing import Optional, TypedDict, List
from src.rag.models import RetrievalResult
from pydantic import BaseModel, Field

class Draft(BaseModel):
        subject: str = Field(description="A concise and clear subject line for the email.")
        recipient: str = Field(description="The email address of the employee who submitted the request.")
        body: str = Field(
                description=(
                "The complete email message including greeting, answer, and a fixed sign-off signature. "
                "The signature MUST end with:\n"
                "Best regards,\n"
                "IT Helpdesk Support Team\n"
                "Contact: support@company.com"
                )
        )
        # confidence: float = Field(description="A score between 0.0 and 1.0 indicating how confident you are that the retrieved context fully answers the request.")


class AgentState(TypedDict, total=False):
        request: str
        employee_email: str
        search_query: str
        iteration: int
        classification: str
        draft: Draft
        # sources: List[str] #######
        quality_score: float
        findings: List[RetrievalResult]
        security_status: str
        decision_flag: bool
        critique: List[str]
        send_status: bool
        # report: Dict       ######     # <-- final validated Pydantic model (as dict)
        
        # HITL
        human_approved: bool
        reviewer_id: str
        approval_comments: Optional[str]
        status: str
        employee_email: str
