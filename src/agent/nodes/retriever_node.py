from src.rag.retriever import retrieve
from src.agent.state import AgentState

def research(state: AgentState):
        retrievalResult = retrieve(state['search_query'], state['classification'], 3)
        print(f"\U0001F50D Research")
        print(f"Retrieved documents: {len(retrievalResult.chunks)}")
        
        for chunk in retrievalResult.chunks:
                text_preview = chunk.text[:200].replace("\n", " ").strip()
                if len(chunk.text) > 200:
                        text_preview += "..."
                print(f"{text_preview}\n")
        return {"findings": retrievalResult}