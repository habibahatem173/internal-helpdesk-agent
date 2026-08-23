from groq import BadRequestError

from src.agent.llm import get_llm
from src.agent.state import AgentState, Draft



def drafter(state: AgentState):
    llm = get_llm()
    structured_llm = llm.with_structured_output(Draft)

    system_prompt = """You are a friendly and efficient Tier-1 IT Support Specialist drafting a response to an internal employee. 

Writing Guidelines:
- Tone: Warm, empathetic, professional, and conversational. Speak like a real person helping a colleague.
- Formatting: 
  * Lead directly with the fastest solution (Self-Service Reset Portal).
  * Use clean, simple bullet points or light numbered steps for actions.
  * Avoid heavy, rigid headers (do NOT use titles like '**Self-Service Password Reset (recommended)**' or dual numbered lists).
  * Keep alternative methods (e.g., submitting a ticket) brief and secondary.
- Signature: Always end with the exact signature:

Best regards,
IT Helpdesk Support Team
support@company.com"""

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
            recipient="unknown",
            body="We were unable to automatically process your request. An agent will review it shortly.",
            # confidence=0.0
        )

    print(f"""\U0001F4DD Draft\n
Subject: {draft_output.subject}\n
Recipient: {draft_output.recipient}\n
Body: {draft_output.body}\n""")
    # score: {draft_output.confidence}\n""")

    return {"draft": draft_output}

