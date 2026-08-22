from typing import List
from datetime import datetime, timezone
from src.api.schemas import PendingDraftItem, EmailDraft

"""# استدعاء الـ LangGraph Compiled Graph الخاص بزميلك"""
from src.agent.graph import app_graph


async def fetch_pending_drafts_from_langgraph() -> List[PendingDraftItem]:
    pending_items = []
    
    all_states = app_graph.checkpointer.list(config=None)
    seen_threads = set()
    
    for checkpoint in all_states:
        thread_id = checkpoint.config.get("configurable", {}).get("thread_id")
        
        if not thread_id or thread_id in seen_threads:
            continue
        seen_threads.add(thread_id)
        
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = app_graph.get_state(config)

        
        if state_snapshot.next:
            state_dict = state_snapshot.values  
            
            
            raw_draft = state_dict.get("draft")
            
            if raw_draft:
                
                if hasattr(raw_draft, "model_dump"):
                    draft_dict = raw_draft.model_dump()
                elif isinstance(raw_draft, dict):
                    draft_dict = raw_draft
                else:
                    draft_dict = raw_draft.__dict__
                    
                
                email_draft = EmailDraft(**draft_dict)

                pending_items.append(
                    PendingDraftItem(
                        draft_id=f"DRF-{thread_id}",
                        thread_id=str(thread_id),
                        created_at=datetime.now(timezone.utc),
                        user_email=email_draft.recipient, 
                        draft=email_draft,
                        security_check_passed=True
                    )
                )

    return pending_items