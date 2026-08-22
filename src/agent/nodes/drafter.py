# from langsmith import BadRequestError

# from src.agent.llm import get_llm
# from src.agent.state import AgentState, Draft



# def drafter(state: AgentState):
#     llm = get_llm()
#     structured_llm = llm.with_structured_output(Draft)

#     system_prompt = """You are an expert Helpdesk Communications Agent. Draft a professional email reply based strictly on the retrieved context. Do not invent answers."""

#     messages = [
#         ("system", system_prompt),
#         ("user", f"""Employee Request: {state['request']}\n
#                     Category: {state.get('classification')}\n
#                     Retrieved KB Findings: {state['findings'].chunks}\n""")
#     ]

#     try:
#         draft_output = structured_llm.invoke(messages)
#     except BadRequestError as e:
#         # Fallback draft if the model refuses or fails tool call
#         draft_output = Draft(
#             subject="Request Update - Unable to Process",
#             recipient="unknown",
#             body="We were unable to automatically process your request. An agent will review it shortly.",
#             # confidence=0.0
#         )

#     print(f"""\U0001F4DD Draft\n
# Subject: {draft_output.subject}\n
# Recipient: {draft_output.recipient}\n
# Body: {draft_output.body}\n""")
#     # score: {draft_output.confidence}\n""")

#     return {"draft": draft_output}

from groq import BadRequestError
from src.agent.llm import get_llm
from src.agent.state import AgentState, Draft

def drafter(state: AgentState):
    # 1. لو الطلب محظور أمنياً، لا داعي لتوليد مسودة أساساً
    if state.get("security_status") == "Blocked":
        print("🛡️ Drafter -> Skipped (Request Blocked)")
        return {"draft": None}

    system_prompt = """You are an expert Helpdesk Communications Agent. Draft a professional email reply based strictly on the retrieved context. Do not invent answers."""

    # التأكد من قراءة الـ chunks بسلاسة
    findings = state.get('findings', [])
    findings_chunks = findings.chunks if hasattr(findings, 'chunks') else findings

    messages = [
        ("system", system_prompt),
        ("user", f"Employee Request: {state['request']}\nCategory: {state.get('classification')}\nRetrieved KB Findings: {findings_chunks}\n")
    ]

    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(Draft)
        draft_output = structured_llm.invoke(messages)
        
    except (BadRequestError, Exception) as e:
        print(f"⚠️ Drafter -> Exception caught ({type(e).__name__}): {e}")
        # Fallback draft safe for evals
        draft_output = Draft(
            subject="Request Update - Unable to Process",
            recipient="unknown",
            body="We were unable to automatically process your request. An agent will review it shortly."
        )

    if draft_output:
        print(f"📝 Draft\nSubject: {draft_output.subject}\nRecipient: {draft_output.recipient}\nBody: {draft_output.body}\n")

    return {"draft": draft_output}