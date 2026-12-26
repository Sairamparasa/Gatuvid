from fastapi import FastAPI
from pydantic import BaseModel
from typing import Literal
from pathlib import Path

from fastapi.staticfiles import StaticFiles
from .chat import reply
from .models import get_model

app = FastAPI()
model = get_model()


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    history: list[Message]


class ChatResponse(BaseModel):
    answer: str


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    history = [msg.model_dump() for msg in request.history]
    return ChatResponse(answer=reply(model, history))

ROOT = Path(__file__).resolve().parents[3]
DIST = ROOT / "frontend" / "dist"

if DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=DIST, html=True),
        name="frontend",
    )