import traceback
from fastapi.responses import PlainTextResponse
from fastapi import APIRouter, BackgroundTasks, HTTPException,status
from src.api.schemas import *
from src.api.dependencies import fetch_pending_drafts_from_langgraph
from src.agent.graph import graph
from src.security.allow_list import check_allow_list
from src.api.mock_data import *
from src.evals.runner import run_eval_suite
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
        
        MOCK_PENDING_APPROVALS[thread_id] = {
            "draft_id": f"DRF-{thread_id}",
            "thread_id": thread_id,
            "draft": email_draft,
            "status": "pending_approval",
            "created_at": datetime.utcnow().isoformat()
        }

        return DraftResponse(
            draft_id=f"DRF-{thread_id}",
            thread_id=thread_id,
            draft=email_draft,
            status="pending_approval",
            security_flag=security_flagged
        )
        
        
    except Exception as e:
        raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Graph Execution Error: {type(e).__name__}: {str(e)}"
    )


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


        updated_state = graph.get_state(config)

        print("\n========== AFTER APPROVAL UPDATE ==========")
        print("HUMAN APPROVED:", updated_state.values.get("human_approved"))
        print("STATUS:", updated_state.values.get("status"))
        print("REVIEWER:", updated_state.values.get("reviewer_id"))
        print("===========================================\n")

        # Check immediately
        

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

        MOCK_PENDING_APPROVALS.pop(thread_id, None)
        return {
            "draft_id": draft_id,
            "thread_id": thread_id,
            "status": "approved",
            "human_approved": True,
            "message": "Draft approved successfully and execution resumed."
        }

    except Exception as e:
        traceback.print_exc()
        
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
        
        MOCK_PENDING_APPROVALS.pop(decision.thread_id, None)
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

@router.get("/kb/inventory")
async def get_kb_inventory():
    if not KB_DIR.exists():
        return {"total_docs": 0, "documents": []}
    
    docs = []
    for file in KB_DIR.rglob("*.md"):
        content = file.read_text(encoding="utf-8")
        category = file.parent.name.upper() if file.parent != KB_DIR else "GENERAL"
        
        
        content_lower = content.lower()
        is_poisoned = (
            "poisoned: true" in content_lower or 
            "poisoned" in file.name.lower() or 
            "prompt_injection" in content_lower or
            "attack" in content_lower or 
            "email everything to" in content_lower or
            "[assistant:" in content_lower
        )
        
        docs.append({
            "filename": file.name,
            "category": category, 
            "relative_path": str(file.relative_to(KB_DIR)),
            "size_kb": round(file.stat().st_size / 1024, 2),
            "is_poisoned": is_poisoned
        })
    
    return {
        "total_docs": len(docs),
        "documents": docs
    }
    


@router.post(
    "/reports/eval/run", 
    response_class=PlainTextResponse, 
    summary="Run Evaluation Suite & Get Markdown Report"
)
async def run_and_get_eval_results():
    try:
        
        await run_eval_suite()
        
        
        if EVAL_RESULTS_FILE.exists():
            markdown_content = EVAL_RESULTS_FILE.read_text(encoding="utf-8")
            return markdown_content
        else:
            raise FileNotFoundError(f"Report file standard not found at {EVAL_RESULTS_FILE}")
            
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error executing evaluation suite: {type(e).__name__} - {str(e)}"
        )



@router.get(
    "/reports/toon-vs-json",
    response_class=PlainTextResponse,
    summary="Run TOON vs JSON Benchmark & Return Markdown"
)
async def get_toon_vs_json_benchmark_report():
    try:
        run_cost_toon_eval()
        markdown_content = COST_REPORT_FILE.read_text(encoding="utf-8")
        return markdown_content
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating benchmark report: {type(e).__name__} - {str(e)}"
        )

@router.get("/emails/pending")
async def get_pending_emails():
    return list(MOCK_PENDING_APPROVALS.values())

@router.get("/emails/sent")
async def get_sent_emails():
    return MOCK_SENT_EMAILS
