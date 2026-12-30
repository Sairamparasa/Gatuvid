import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from langgraph.checkpoint.postgres import PostgresSaver
from sqlalchemy.orm import sessionmaker

from .agent import get_agent
from .checkpoint import create_pool
from .db.session import create_db_engine
from .models import get_model
from .routers.chat import router as chat_router
from .routers.conversations import router as conversation_router


logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = create_pool()
    engine = create_db_engine()

    try:
        pool.open(wait=True)

        app.state.agent = get_agent(PostgresSaver(pool))

        app.state.rag_model = get_model()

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


ROOT = Path(__file__).resolve().parents[3]
DIST = ROOT / "frontend" / "dist"

if DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=DIST, html=True),
        name="frontend",
    )