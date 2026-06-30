import asyncio
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Session:
    """In-memory session store for chat history"""
    session_id : str
    system_prompt : str
    history: list = field(default_factory=list)
    cancelled: bool = False
    queue: asyncio.Queue = field(default_factory=asyncio.Queue)

_store: dict[str, Session] = {}
#_store acts like a temporary db

def create(session_id: str, system_prompt: str) -> Session:
    session = Session(
        session_id=session_id,
        system_prompt=system_prompt,
    )
    _store[session_id] = session
    return session

def get(session_id: str) -> Optional[Session]:
    return _store.get(session_id)

def delete(session_id: str) -> None:
    _store.pop(session_id, None)

