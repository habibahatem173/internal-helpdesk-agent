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
async def approve_draft(draft_id: str, request: ApprovalDecisionInput):
    thread_id = request.thread_id
    config = {"configurable": {"thread_id": thread_id}}
    
    
    state = graph.get_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Draft not found")

    
    draft_obj = state.values.get("draft")
    recipient = None
    if isinstance(draft_obj, dict):
        recipient = draft_obj.get("recipient")
    elif hasattr(draft_obj, "recipient"):
        recipient = draft_obj.recipient

    email_value = state.values.get("employee_email") or recipient or "employee@company.com"

    
    try:
        
        graph.update_state(
            config, 
            {
                "status": "approved", 
                "human_approved": True, 
                "employee_email": email_value
            }
        )
        
        graph.invoke(Command(resume={"approved": True, "comments": request.comments}), config)
    except Exception as e:
        
        try:
            graph.invoke(None, config)
        except Exception as inner_e:
            print(f"[GRAPH WARNING] Execution resumed with notice: {inner_e}")

    return {
        "draft_id": draft_id,
        "thread_id": thread_id,
        "status": "approved",
        "message": "Draft approved successfully and execution resumed."
    }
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
    

