from src.rag.retriever import retrieve
from src.agent.AgentState import AgentState

def research(state: AgentState):
    ctx = retrieve(state["request"])
    state["context"] = ctx
    print(f"Retrieved context: {state['context']}")
    return ctx