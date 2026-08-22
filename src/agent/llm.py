import os

from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import src.agent.config

from langchain_core.globals import set_llm_cache
from langchain_community.cache import SQLiteCache

# تخزين الإجابات في قاعدة بيانات محلياً
set_llm_cache(SQLiteCache(database_path=".langchain.db"))

load_dotenv()
HARDCODED_KEY = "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"

DEFAULT_MODEL = "openai/gpt-oss-120b"
llm = None
def get_llm(model_name: str = DEFAULT_MODEL, temperature: float = 0.2):
    global llm
    
    api_key = os.getenv("GROQ_API_KEY") or HARDCODED_KEY
    
    
    # llm = ChatGroq(model=model_name, temperature=temperature)
    # print("Using LLM model")
    
    if llm is None:
        llm = ChatGroq(
            model=model_name,
            temperature=temperature,
            max_retries=5,
            groq_api_key=api_key
        )
        print(f"Using Groq LLM model: {model_name}")
    return llm
