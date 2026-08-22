from src.rag.retriever import retrieve
from src.agent.state import AgentState

def research(state: AgentState):
        retrievalResult = retrieve(state['search_query'])
        print(f"\U0001F50D Research")
        return {"findings": retrievalResult}