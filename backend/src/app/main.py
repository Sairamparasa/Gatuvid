import logging
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID
from .routers.conversations import router as conversation_router
from sqlalchemy.orm import sessionmaker
from .db.session import create_db_engine
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from langgraph.checkpoint.postgres import PostgresSaver
from pydantic import BaseModel
from .routers.chat import router as chat_router
from .agent import get_agent
from .chat import reply
from .checkpoint import create_pool

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = create_pool()
    engine = create_db_engine()

    try:
        pool.open(wait=True)

        app.state.agent = get_agent(PostgresSaver(pool))
        app.state.session_factory = sessionmaker(
            bind=engine,
            expire_on_commit=False,
        )

        yield
    finally:
        pool.close()
        engine.dispose()

app = FastAPI(lifespan=lifespan)
app.include_router(conversation_router)
app.include_router(chat_router)
class ChatRequest(BaseModel):
    thread_id: UUID
    message: str


class ChatResponse(BaseModel):
    answer: str


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    return ChatResponse(
        answer=reply(
            request.app.state.agent,
            payload.message,
            str(payload.thread_id),
        )
    )


ROOT = Path(__file__).resolve().parents[3]
DIST = ROOT / "frontend" / "dist"

if DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=DIST, html=True),
        name="frontend",
    )