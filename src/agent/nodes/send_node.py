from src.agent.state import AgentState

def send_email(state:AgentState):
    draft = state["draft"]
    
    print("\n--- [MOCK SEND EXECUTED] ---")
    print(f"To: {draft.recipient}")
    print(f"Subject: {draft.subject}")
    print(f"{draft.body}")
    print("Status: Simulated successfully (No real email sent)\n")
    
    return {"send_status": True}