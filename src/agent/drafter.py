from src.agent.research import research
from src.agent.llm import llm
from src.agent.AgentState import AgentState
from pydantic import BaseModel, Field

class Draft(BaseModel):
    subject: str = Field(description="A concise and clear subject line for the email.")
    recipient: str = Field(description="The email address of the employee who submitted the request.")
    body: str = Field(description="The complete email message, including greeting, answer/policy, and sign-off. Formatted with line breaks for readability.")
    confidence: float = Field(description="A score between 0.0 and 1.0 indicating how confident you are that the retrieved context fully answers the request.")

def drafter(state: AgentState):
    structured_llm = llm.with_structured_output(Draft)

    system_prompt = """You are an expert Helpdesk Communications Agent. Draft a professional email reply based strictly on the retrieved context. Do not invent answers."""

    messages = [
        ("system", system_prompt),
        ("user", f"""Employee Request: {state['request']}\n
                    Category: {state.get('classification')}\n
                    Retrieved KB Context: {state['context']}""")
    ]

    draft_output = structured_llm.invoke(messages)
    state["draft"] = draft_output
    print(f"Draft created: {state['draft']}")
    return {"draft": draft_output}