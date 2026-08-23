from fastapi import APIRouter, BackgroundTasks, HTTPException,status
from src.api.schemas import *
from src.api.dependencies import fetch_pending_drafts_from_langgraph
from src.agent.graph import graph
from src.security.allow_list import check_allow_list
from src.api.mock_data import *
from src.evals.cost_toon_eval import run_cost_toon_eval
import uuid, json
import asyncio
from pathlib import Path
from datetime import datetime
from langgraph.types import Command


BASE_DIR = Path(__file__).resolve().parent.parent.parent

REPORT_FILE = BASE_DIR / "reports" / "security_report.md"
EVAL_RESULTS_FILE = BASE_DIR / "reports" / "eval_results.json"
KB_DIR = BASE_DIR / "data" / "knowledge_base"
COST_REPORT_FILE = BASE_DIR / "reports" / "cost_and_toon.md"

router = APIRouter(prefix="/api/v1")

@router.post("/draft", response_model=DraftResponse)
async def create_email_draft(request: HelpdeskRequest):
    
    try:
        initial_state = {
            "request": request.issue_description,
            "requester_email": request.requester_email, 
            "iteration": 0,
            "classification": "",
            "context": "",
            "draft": {},
            "quality_score": 0.0,
            "critique": [],
            "report": {},
            "security_flag": False
        }
        
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        
        final_state = await graph.ainvoke(initial_state, config=config)
        
        
        raw_draft = final_state.get("draft")
        if hasattr(raw_draft, "model_dump"):
            draft_dict = raw_draft.model_dump()
        else:
            draft_dict = raw_draft

        email_draft = EmailDraft(**draft_dict)
        security_flagged = final_state.get("security_flag", False)

        return DraftResponse(
            draft_id=f"DRF-{thread_id}",
            thread_id=thread_id,
            draft=email_draft,
            status="pending_approval",
            security_flag=security_flagged
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Graph Execution Error: {str(e)}")
    


@router.get("/draft/pending", response_model=list[DraftResponse])
async def get_pending_drafts():
    try:
        pending_list = await fetch_pending_drafts_from_langgraph()
        return pending_list
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error fetching pending drafts: {str(e)}")
    
    

from langgraph.types import Command


@router.post("/draft/{draft_id}/approve")
async def approve_draft(
    draft_id: str,
    request: ApprovalDecisionInput
):
    thread_id = request.thread_id
    config = {"configurable": {"thread_id": thread_id}}

    state = graph.get_state(config)

    if not state.values:
        raise HTTPException(
            status_code=404,
            detail="Draft not found"
        )

    draft_obj = state.values.get("draft")

    recipient = None

    if isinstance(draft_obj, dict):
        recipient = draft_obj.get("recipient")

    elif hasattr(draft_obj, "recipient"):
        recipient = draft_obj.recipient

    email_value = (
        state.values.get("employee_email")
        or recipient
        or "employee@company.com"
    )

    try:

        
        graph.update_state(
            config,
            {
                "status": "approved",
                "human_approved": True,
                "reviewer_id": request.reviewer_id,
                "approval_comments": request.comments,
                "employee_email": email_value
            }
        )

        # Check immediately
        updated_state = graph.get_state(config)



        # Resume graph
        graph.invoke(
            Command(
                resume={
                    "approved": True,
                    "comments": request.comments
                }
            ),
            config
        )

        return {
            "draft_id": draft_id,
            "thread_id": thread_id,
            "status": "approved",
            "human_approved": True,
            "message": "Draft approved successfully and execution resumed."
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Approval execution failed: {str(e)}"
        )
        
        
        
        
@router.post("/draft/{draft_id}/reject", response_model=ApprovalResponse)
async def reject_draft(draft_id: str, decision: ApprovalDecisionInput):
    try:
        
        config = {"configurable": {"thread_id": decision.thread_id}}
        graph.update_state(config, {
            "decision_flag": False,
            "critique": [f"Rejected by {decision.reviewer_id}: {decision.comments}"]
        })
        
        
        return ApprovalResponse(
            draft_id=draft_id,
            thread_id=decision.thread_id,
            status="rejected",
            message="Draft rejected and feedback recorded."
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error rejecting draft: {str(e)}")
    

NOTIFICATIONS_DB = []

@router.post("/send", response_model=SendResultResponse)
async def send_mock_email(draft_id: str, thread_id: str):
    try:
        # ---------------------------------------------------------
        # 1. Get the LangGraph state
        # ---------------------------------------------------------
        config = {"configurable": {"thread_id": thread_id}}

        state_snapshot = graph.get_state(config)

        if not state_snapshot or not state_snapshot.values:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Draft/thread not found."
            )

        state_values = state_snapshot.values

        # ---------------------------------------------------------
        # 2. Verify that the draft_id belongs to this thread
        # ---------------------------------------------------------
        stored_draft_id = state_values.get("draft_id")

        if stored_draft_id and stored_draft_id != draft_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Draft ID does not match the requested thread."
            )

        # ---------------------------------------------------------
        # 3. SECURITY GATE
        # ---------------------------------------------------------
        security_flag = state_values.get("security_flag", False)

        if security_flag:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Blocked: Security flag is set on this request."
            )

        # ---------------------------------------------------------
        # 4. HITL GATE
        # ---------------------------------------------------------
        human_approved = state_values.get("human_approved", False)

        if human_approved is not True:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Blocked: Human approval is required before sending."
            )

        # ---------------------------------------------------------
        # 5. Get draft from LangGraph state
        # ---------------------------------------------------------
        draft_data = state_values.get("draft")

        if not draft_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Draft not found in state."
            )

        # ---------------------------------------------------------
        # 6. Safely convert draft to dictionary
        # ---------------------------------------------------------
        if hasattr(draft_data, "model_dump"):
            draft_dict = draft_data.model_dump()

        elif isinstance(draft_data, dict):
            draft_dict = draft_data.copy()

        else:
            draft_dict = getattr(draft_data, "__dict__", {})

        # ---------------------------------------------------------
        # 7. Validate using Pydantic
        # ---------------------------------------------------------
        try:
            email_draft = EmailDraft(**draft_dict)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid draft data: {str(e)}"
            )

        # ---------------------------------------------------------
        # 8. Create notification snippet
        # ---------------------------------------------------------
        snippet = (
            email_draft.body[:120] + "..."
            if len(email_draft.body) > 120
            else email_draft.body
        )

        sent_timestamp = datetime.utcnow().strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )

        # ---------------------------------------------------------
        # 9. Create notification
        # ---------------------------------------------------------
        notification_payload = SentEmailNotification(
            draft_id=draft_id,
            recipient=email_draft.recipient,
            subject=email_draft.subject,
            body_snippet=snippet,
            sent_at=sent_timestamp
        )

        # ---------------------------------------------------------
        # 10. Save mock notification
        # ---------------------------------------------------------
        NOTIFICATIONS_DB.append(notification_payload)

        # ---------------------------------------------------------
        # 11. Save mock sent email
        # ---------------------------------------------------------
        MOCK_SENT_EMAILS.append(
            {
                "id": f"sent-{draft_id}",
                "timestamp": sent_timestamp,
                "recipient": email_draft.recipient,
                "subject": email_draft.subject,
                "body": email_draft.body,
                "approved_by": state_values.get(
                    "reviewer_id",
                    "human_admin"
                )
            }
        )

        # ---------------------------------------------------------
        # 12. Return successful mock delivery
        # ---------------------------------------------------------
        mock_delivery_message = (
            f"✅ Email sent successfully to "
            f"{email_draft.recipient}!"
        )

        return SendResultResponse(
            draft_id=draft_id,
            sent_status=True,
            mock_delivery_message=mock_delivery_message,
            notification=notification_payload
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending email: {str(e)}"
        )
        
        
        
        
@router.get("/notifications/latest", response_model=Optional[SentEmailNotification])
async def get_latest_notification():
    if not NOTIFICATIONS_DB:
        return None
    return NOTIFICATIONS_DB[-1]

        
