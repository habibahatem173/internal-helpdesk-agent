from langgraph.types import Command
from sqlalchemy import false
from src.agent.graph import build_graph

def run_graph():
    graph = build_graph()
    initial_state = {
    "request": "user_email: alex.smith@company.com, Hi, I locked my laptop after entering the wrong password three times. How do I unlock my account?",
    "employee_email": "alex.smith@company.com",
    "search_query": "",
    "iteration": 0,
    "classification": "",
    "draft": {},
    "quality_score": 0.0,
    "findings": [],
    "security_status": "Pending",
    "decision_flag": False,
    "critique": [],
    "send_status": False
    }


    config = {"configurable": {"thread_id": "ticket_1234"}}

    graph.invoke(initial_state, config)

    # Graph execution is now PAUSED. You can query current state to show UI:
    current_state = graph.get_state(config)

    if current_state.tasks and current_state.tasks[0].interrupts:
        print("\nPending Human Approval Payload")

    # --- PHASE 2: Resume graph when human clicks Approve/Reject ---
    human_input = {"approved": True, "feedback": "Approved for sending."}
    current_state = graph.get_state(config)
    graph.invoke(Command(resume=human_input), config)

run_graph()

