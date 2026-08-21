from src.agent.llm import create_llm
from src.agent.AgentState import AgentState

def classifier(state: AgentState):
    llm = create_llm()
    messages = [
    {"role": "system", "content": """You are an intelligent routing assistant for an internal corporate helpdesk. Your task is to analyze incoming employee requests and classify them so the system can retrieve the correct documentation from the knowledge base.

                                    Categories & Definitions:
                                    * IT: Select this if the request involves software, hardware, network issues, password resets, system access, or technical troubleshooting.
                                    * HR: Select this if the request involves payroll, benefits, vacation/PTO, workplace policies, or onboarding/offboarding.
                                    * Unknown: Select this if the request is spam, incomprehensible, or clearly does not belong to IT or HR.

                                    Instructions:
                                    Analyze the provided employee request below and classify it.
                                    You must respond with EXACTLY ONE WORD from the categories above: "IT", "HR", or "Unknown". Do not include any punctuation, conversational text, or explanations.
                                    """},

    {"role": "user", "content": state["request"]} # request
    ]
    text = llm.invoke(messages).content
    state["classification"] = text.strip()  
    print(f"Classified request as: {state['classification']}")
    return text
