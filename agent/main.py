import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agent.agent import repo_agent

load_dotenv()

session_service = InMemorySessionService()
runner = Runner(
    agent=repo_agent,
    app_name="repo_analyser",
    session_service=session_service
)

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    session_id: str
    message: str

class QueryResponse(BaseModel):
    session_id: str
    answer: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=QueryResponse)
async def chat(req: QueryRequest):
    # Create session if it doesn't exist
    existing = await session_service.get_session(
        app_name="repo_analyser",
        user_id="user1",
        session_id=req.session_id
    )
    if not existing:
        await session_service.create_session(
            app_name="repo_analyser",
            user_id="user1",
            session_id=req.session_id
        )

    message = types.Content(
        role="user",
        parts=[types.Part(text=req.message)]
    )

    answer = ""
    try:
        async for event in runner.run_async(
            user_id="user1",
            session_id=req.session_id,
            new_message=message
        ):
            if event.is_final_response():
                answer = event.content.parts[0].text
    except Exception as e:
        import logging
        logging.error(f"Error in chat endpoint: {e}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=str(e))

    return QueryResponse(session_id=req.session_id, answer=answer)