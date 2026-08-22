from langsmith import BadRequestError

from src.agent.llm import get_llm
from src.agent.state import AgentState, Draft



def drafter(state: AgentState):
    llm = get_llm()
    structured_llm = llm.with_structured_output(Draft)

    system_prompt = """You are an expert Helpdesk Communications Agent. Draft a professional email reply based strictly on the retrieved context. Do not invent answers."""

    messages = [
        ("system", system_prompt),
        ("user", f"""Employee Request: {state['request']}\n
                    Category: {state.get('classification')}\n
                    Retrieved KB Findings: {state['findings'].chunks}\n""")
    ]

    try:
        draft_output = structured_llm.invoke(messages)
    except BadRequestError as e:
        # Fallback draft if the model refuses or fails tool call
        draft_output = Draft(
            subject="Request Update - Unable to Process",
            recipient=state.get("user_email", ""),
            body="We were unable to automatically process your request. An agent will review it shortly.",
            # confidence=0.0
        )

    print(f"""\U0001F4DD Draft\n
Subject: {draft_output.subject}\n
Recipient: {draft_output.recipient}\n
Body: {draft_output.body}\n""")
    # score: {draft_output.confidence}\n""")

    return {"draft": draft_output}