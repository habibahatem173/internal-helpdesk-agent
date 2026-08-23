from fastapi import APIRouter, BackgroundTasks, HTTPException,status
from src.api.schemas import *
from src.api.dependencies import fetch_pending_drafts_from_langgraph
from src.agent.graph import graph
from src.security.allow_list import check_allow_list
from src.api.mock_data import *
from src.evals.cost_toon_eval import run_cost_toon_eval
import uuid
import asyncio
from pathlib import Path
from datetime import datetime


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
    
    

@router.post("/draft/{draft_id}/approve", response_model=ApprovalResponse)
async def approve_draft(draft_id: str, decision: ApprovalDecisionInput):
    from src.agent.graph import graph
    try:
        
        config = {"configurable": {"thread_id": decision.thread_id}}
        state_snapshot = graph.get_state(config)
        state_values = state_snapshot.values if state_snapshot else {}
        
        user_request = state_values.get("request") or state_values.get("issue_description") or ""
        
        graph.update_state(
            config, 
            {
                "decision_flag": True, 
                "critique": [],
                "status": "approved"
            }
        )
        
        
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
    

@router.post("/send",response_model=SendResultResponse)
async def send_mock_email(draft_id: str, thread_id: str):
    try:
        
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = graph.get_state(config)
        state_values = state_snapshot.values if state_snapshot else {}
        if state_values.get("security_flag", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="Blocked: Security flag is set on this request."
            )

        draft_data = state_values.get("draft")
        verified_requester = state_values.get("requester_email", "") or state_values.get("user_email", "")
        
        if not draft_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Draft not found.")
        
        if hasattr(draft_data, "model_dump"):
            draft_dict = draft_data.model_dump()
        elif isinstance(draft_data, dict):
            draft_dict = draft_data.copy()
        else:
            draft_dict = getattr(draft_data, "__dict__", {})
        email_draft = EmailDraft(**draft_dict)
        
        allow_result = check_allow_list(
            draft=draft_data,
            verified_requester_email=verified_requester
        )

        if not allow_result.allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Allow-list validation failed: {allow_result.reason}"
            )
            
            
        mock_delivery_message = f"MOCK EMAIL SENT | To: {email_draft.recipient} | Subject: '{email_draft.subject}'"
        
        MOCK_SENT_EMAILS.append({
            "id": f"sent-{draft_id}",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "recipient": email_draft.recipient,
            "subject": email_draft.subject,
            "body": email_draft.body,
            "approved_by": "human_admin"
        })
        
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
    
@router.get("/sent")
async def get_sent_emails():
    return {"total": len(MOCK_SENT_EMAILS), "sent_emails": MOCK_SENT_EMAILS}


@router.get("/reports/security")
async def get_security_report():
    if not REPORT_FILE.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Security report file not found."
        )
    content = REPORT_FILE.read_text(encoding="utf-8")
    return {"report_markdown": content}



@router.get("/reports/eval")
async def get_eval_results():
    if not EVAL_RESULTS_FILE.exists():
        return {"status": "no_results", "metrics": {}}
    import json
    with EVAL_RESULTS_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data


@router.get("/requests/incoming")
async def get_incoming_requests():
    
    return {
        "total": len(MOCK_INCOMING_REQUESTS),
        "requests": MOCK_INCOMING_REQUESTS
    }
    

async def run_benchmark_task():
    """
    Background worker function that executes the eval suite and saves results.
    """
    try:
        
        proc = await asyncio.create_subprocess_exec(
            "python", "-m", "src.eval.runner",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        if proc.returncode != 0:
            print(f"[EVAL ERROR] {stderr.decode()}")
        else:
            print("[EVAL SUCCESS] Benchmark evaluation completed successfully.")
    except Exception as err:
        print(f"[EVAL EXCEPTION] Failed to run eval benchmark: {str(err)}")



@router.post("/eval/run")
async def run_eval_benchmark(background_tasks: BackgroundTasks):
    
    try:
        
        background_tasks.add_task(run_benchmark_task)
        
        return {
            "status": "started",
            "message": "Benchmark evaluation run has been triggered in the background.",
            "report_path": str(EVAL_RESULTS_FILE)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate benchmark evaluation: {str(e)}"
        )
        
@router.get("/reports/cost-toon")
async def get_cost_toon_report():
    try:
        
        if not COST_REPORT_FILE.exists():
            run_cost_toon_eval()
            
        content = COST_REPORT_FILE.read_text(encoding="utf-8")
        return {
            "status": "success",
            "report_markdown": content
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading cost and TOON report: {str(e)}"
        )
            
