from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import src.agent.config

DEFAULT_MODEL = "openai/gpt-oss-120b"
llm = None
def create_llm(model_name: str = DEFAULT_MODEL, temperature: float = 0.2):
    global llm
    llm = ChatGroq(model=model_name, temperature=temperature)
    print("Smoke test →", llm.invoke("Reply with exactly: OK").content)
    return llm
