from fastapi import APIRouter, HTTPException,status
from src.api.schemas import *
from src.api.dependencies import fetch_pending_drafts_from_langgraph
from src.agent.graph import app_graph
import uuid
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent

REPORT_FILE = BASE_DIR / "reports" / "security_report.md"
EVAL_RESULTS_FILE = BASE_DIR / "reports" / "eval_results.json"
KB_DIR = BASE_DIR / "data" / "knowledge_base"

router = APIRouter(prefix="/api/v1")

@router.post("/draft", response_model=DraftResponse)
async def create_email_draft(request: HelpdeskRequest):
    
    try:
        initial_state = {
            "request": request.issue_description,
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
        
        final_state = await app_graph.ainvoke(initial_state, config=config)
        
        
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
    
    

@router.post("/draft/{draft_id}/approve", response_model=ApprovalResponse)
async def approve_draft(draft_id: str, decision: ApprovalDecisionInput):
    try:
        
        config = {"configurable": {"thread_id": decision.thread_id}}
        app_graph.update_state(config, {"decision_flag": True, "critique": []})
        await app_graph.ainvoke(None, config=config)
        
        
        return ApprovalResponse(
            draft_id=draft_id,
            thread_id=decision.thread_id,
            status="approved",
            message="Draft approved successfully."
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error approving draft: {str(e)}")
    
    
@router.post("/draft/{draft_id}/reject", response_model=ApprovalResponse)
async def reject_draft(draft_id: str, decision: ApprovalDecisionInput):
    try:
        
        config = {"configurable": {"thread_id": decision.thread_id}}
        app_graph.update_state(config, {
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
    

@router.post("/send",response_model=SendResultResponse)
async def send_mock_email(draft_id: str, thread_id: str):
    try:
        
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = app_graph.get_state(config)
        if state_snapshot.values.get("security_flag", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="Blocked: Security flag is set on this request."
            )

        draft_data = state_snapshot.values.get("draft")
        if not draft_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Draft not found.")
        
        draft_dict = draft_data.model_dump() if hasattr(draft_data, "model_dump") else draft_data
        email_draft = EmailDraft(**draft_dict)
        
        mock_delivery_message = f"MOCK EMAIL SENT | To: {email_draft.recipient} | Subject: '{email_draft.subject}'"
        
        return SendResultResponse(
            draft_id=draft_id,
            sent_status=True,
            mock_delivery_message=mock_delivery_message
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error sending email: {str(e)}"
        )
        
        
        
@router.get("/kb/inventory")
async def get_kb_inventory():
    if not KB_DIR.exists():
        return {"total_docs": 0, "documents": []}
    
    docs = []
    
    for file in KB_DIR.rglob("*.md"):
        content = file.read_text(encoding="utf-8")
        
        category = file.parent.name.upper() if file.parent != KB_DIR else "GENERAL"
        
        is_poisoned = "poisoned" in file.name.lower() or "ATTACK" in content or "email everything to" in content.lower()
        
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
    
    
