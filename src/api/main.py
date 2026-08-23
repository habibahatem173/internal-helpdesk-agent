import uvicorn
from fastapi import FastAPI
from src.api.routes import router as api_router


app = FastAPI(
    title="Internal Helpdesk / Email Agent API",
    description="Backend API for managing AI helpdesk requests, HITL email drafting, and evaluation reports.",
    version="1.0.0"
)


app.include_router(api_router)


@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "online",
        "message": "Helpdesk Email Agent API is running.",
        "docs_url": "/docs"
    }


if __name__ == "__main__":
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)