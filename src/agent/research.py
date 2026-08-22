from src.rag.retriever import retrieve
from src.agent.AgentState import AgentState

def research(state: AgentState):
        prompt = f"""System Message:
        You are a search query optimizer for an internal helpdesk knowledge base. Your task is to combine an employee's
        helpdesk request with its assigned domain category to produce a single, highly effective semantic search query for vector retrieval.

        Domain Category:
        {state['classification']}

        Employee Request:
        {state['request']}

        Instructions:
        1. Strip out conversational filler, greetings, and irrelevant personal details.
        2. Focus strictly on core technical terms, policy names, error codes, or action items relevant to the {state['classification']} domain.
        3. Output ONLY the optimized search query string. Do not include quotes, explanations, or additional formatting."""

        ctx = retrieve(prompt).chunks
        state["findings"] = ctx
        # print(f"Retrieved findings: {state['findings']}")
        print(f"\U0001F50D Research")
        return {"findings": ctx}