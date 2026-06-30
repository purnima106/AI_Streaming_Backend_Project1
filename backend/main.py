import asyncio
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from openai import AsyncOpenAI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator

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

    chat_session = sessions.get(session_id)

    if not chat_session:
        return

    full_response = []

    try:

        stream = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": chat_session.system_prompt
                },
                *chat_session.history
            ],
            stream=True,
        )

        async for chunk in stream:

            if chat_session.cancelled:
                break

            delta = chunk.choices[0].delta.content

            if not delta:
                continue

            full_response.append(delta)

            await chat_session.queue.put(
                ("token", delta)
            )

        if full_response:

            chat_session.history.append(
                {
                    "role": "assistant",
                    "content": "".join(full_response)
                }
            )

        await chat_session.queue.put(
            ("done", None)
        )

    except Exception as e:

        await chat_session.queue.put(
            ("error", str(e))
        )

@app.get("/stream/{session_id}")
async def stream(session_id: str):
    chat_session = sessions.get(session_id)

    if not chat_session:
        return{"error": "Session Not Found"}

    async def event_generator() -> AsyncGenerator[str, None]:
        while True:

            event, payload = await chat_session.queue.get()

            if event == "token":

                payload = payload.replace("\n", "\\n")

                yield f"data: {payload}\n\n"

            elif event == "done":

                yield "event: done\ndata: [DONE]\n\n"

                break

            elif event == "error":

                yield f"event: error\ndata: {payload}\n\n"

                break

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )

@app.delete("/cancel/{session_id}")
async def cancel(session_id: str):

    chat_session = sessions.get(session_id)

    if chat_session:
        chat_session.cancelled = True

    return {"cancelled": True}

@app.delete("/session/{session_id}")
async def clear_session(session_id: str):

    sessions.delete(session_id)

    return {"deleted": True}