import asyncio
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from openai import AsyncOpenAI
from pydantic import BaseModel

import sessions

# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------

load_dotenv()

client = AsyncOpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# --------------------------------------------------
# FastAPI App
# --------------------------------------------------

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# System Prompts
# --------------------------------------------------

SYSTEM_PROMPTS = {
    "default": "You are a helpful assistant.",
    "concise": "You are a concise assistant. Keep replies under 3 sentences.",
    "socratic": "You are a Socratic tutor. Ask a question before answering.",
}

# --------------------------------------------------
# Request Model
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    system_prompt_key: str = "default"


# --------------------------------------------------
# Routes
# --------------------------------------------------

@app.get("/")
async def home():
    return {
        "message": "Welcome to the AI Streaming Platform"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok"
    }


@app.post("/chat")
async def chat(req: ChatRequest):

    # Create new session if required
    sid = req.session_id or str(uuid.uuid4())

    chat_session = sessions.get(sid)

    if not chat_session:
        system_prompt = SYSTEM_PROMPTS.get(
            req.system_prompt_key,
            SYSTEM_PROMPTS["default"]
        )

        chat_session = sessions.create(
            sid,
            system_prompt
        )

    # Reset cancellation flag
    chat_session.cancelled = False

    # Store user message
    chat_session.history.append(
        {
            "role": "user",
            "content": req.message
        }
    )

    # Start background streaming task
    asyncio.create_task(
        _run_stream(sid)
    )

    return {
        "session_id": sid
    }


# --------------------------------------------------
# Placeholder Streaming Function
# --------------------------------------------------

async def _run_stream(session_id: str):
    print(f"Streaming started for session : {session_id}")