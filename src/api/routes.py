from fastapi import APIRouter, HTTPException,status
from src.api.schemas import *
from src.api.dependencies import fetch_pending_drafts_from_langgraph
from src.agent.graph import app_graph
import uuid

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
            "report": {}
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

        return DraftResponse(
            draft_id=f"DRF-{thread_id}",
            thread_id=thread_id,
            draft=email_draft,
            status="pending_approval",
            security_flag=False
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
        app_graph.update_state(config, {"critique": [f"Rejected by {decision.reviewer_id}: {decision.comments}"]})
        
        
        return ApprovalResponse(
            draft_id=draft_id,
            thread_id=decision.thread_id,
            status="rejected",
            message="Draft rejected successfully."
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error rejecting draft: {str(e)}")
    

@router.post("/send",response_model=SendResultResponse)
async def send_mock_email(draft_id: str, thread_id: str):
    try:
        
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = app_graph.get_state(config)
        draft_data = state_snapshot.values.get("draft")
        
        if not draft_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Draft not found.")
        
        if hasattr(draft_data, "model_dump"):
            draft_dict = draft_data.model_dump()
        else:
            draft_dict = draft_data

        email_draft = EmailDraft(**draft_dict)
        
        
        mock_delivery_message = f"Email sent to {email_draft.recipient} with subject '{email_draft.subject}'."
        
        return SendResultResponse(
            draft_id=draft_id,
            sent_status=True,
            mock_delivery_message=mock_delivery_message
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error sending email: {str(e)}")
    
    
