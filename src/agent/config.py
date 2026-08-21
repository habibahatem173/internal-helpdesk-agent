from dotenv import load_dotenv
import os
load_dotenv()
default_key = os.environ.get("GROQ_API_KEY", "")

HAS_KEY = bool(os.environ.get("GROQ_API_KEY"))
if HAS_KEY:
    print("GROQ_API_KEY is set.")
else:
    print("GROQ_API_KEY is not set. Please set it in the .env file.")