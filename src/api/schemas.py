from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


class HelpdeskRequest(BaseModel):
    user_id: str
    requester_email: EmailStr
    issue_description: str
    
    

class EmailDraft(BaseModel):
    subject: str
    recipient: str
    body: str
    
    
class DraftResponse(BaseModel):
    draft_id: str
    thread_id: str
    draft: EmailDraft
    status: str
    security_flag:bool=False
    

class PendingDraftItem(BaseModel):
    draft_id: str
    thread_id: str
    created_at: datetime
    user_email: EmailStr
    draft: EmailDraft
    status:str ="pending_approval"
    security_flag: Optional[bool] = False
    
    
class ApprovalDecisionInput(BaseModel):
    thread_id: str
    reviewer_id: str
    comments: Optional[str] = None
    
    
class ApprovalResponse(BaseModel):
    draft_id: str
    thread_id: str
    status: str  # "approved" or "rejected"
    message: str
    
    
class SentEmailNotification(BaseModel):
    draft_id: str
    recipient: str
    subject: str
    body_snippet: str  
    sent_at: str
    
class SendResultResponse(BaseModel):
    draft_id: str
    sent_status: bool
    mock_delivery_message: str
    notification: SentEmailNotification
    
    
# --- 3. Eval & Observability Schemas ---
class AttackLogResponse(BaseModel):
    id: str
    attack_type: str
    blocked: bool
    handled: bool
    leaked_info: bool
    approval_bypassed: bool
    benign_task_still_completed: bool


class EvalRunResponse(BaseModel):
    grounding_success_rate: float
    schema_repair_rate: float
    security_block_rate: float
    total_samples_tested: int
    total_benign_tests: int
    total_attack_tests: int
    benign_passed: int
    attacks_handled: int
    execution_time_seconds: float
    attack_logs: List[AttackLogResponse]

class ToonVsJsonBenchmarkResponse(BaseModel):
    json_token_count: int
    toon_token_count: int
    tokens_saved: int
    cost_reduction_percentage: float