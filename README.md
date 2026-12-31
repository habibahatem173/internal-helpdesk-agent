# Internal Helpdesk / Email Agent

A multi-agent IT/HR helpdesk. It classifies an employee's request, retrieves information from an internal knowledge base and drafts a reply email. Sending is mocked and requires human approval.

## How It Works

```mermaid
flowchart TD
    A[Request] --> B[Classifier] --> C[Planner] --> D[Retriever] --> E[Security Guard]
    E -->|blocked| X[End]
    E -->|approved| F[Drafter] --> G[Critic]
    G -->|retry| C
    G -->|approved| H[Human Approval]
    H -->|retry| C
    H -->|approved| I[Allow-list Check]
    I -->|blocked| X
    I -->|approved| J[Mock Send]
```

## Features
- Answers drawn from IT and HR knowledge base documents
- Human approval before any email is (mock) sent
- Security guard against prompt injection, plus a recipient allow-list
- Evaluation, security and TOON-vs-JSON cost reports in `reports/`

## Tech Stack
Python, LangGraph, LlamaIndex, ChromaDB, Groq, FastAPI, Streamlit

## Setup

```bash
git clone https://github.com/habibahatem173/internal-helpdesk-agent.git
cd internal-helpdesk-agent
python -m venv .venv
.venv\Scripts\activate.bat        # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install langchain-groq langchain-community pyngrok
```

Create a `.env` file with your own key:

```
GROQ_API_KEY=your_groq_api_key
```

To point the UI at your local API, create `.streamlit/secrets.toml`:

```toml
FASTAPI_BASE_URL = "http://localhost:8000"
```

## Run the Application

Start the API:

```bash
python -m src.api.main
```

In a second terminal (with the environment activated), start the UI:

```bash
streamlit run app.py
```

API docs are at http://localhost:8000/docs.

**Optional public access:** `python runtunnel.py` opens an ngrok tunnel. Use your own ngrok token and domain.
