from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..chat import reply
from ..db.models import Conversation, Message

router = APIRouter(prefix="/api/chat")


class ChatRequest(BaseModel):
    thread_id: UUID
    message: str


class ChatResponse(BaseModel):
    answer: str


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    factory = request.app.state.session_factory

    with factory() as session:
        if session.get(Conversation, payload.thread_id) is None:
            raise HTTPException(404, "Conversation not found")

    answer = reply(
        request.app.state.agent,
        payload.message,
        str(payload.thread_id),
    )

    with factory.begin() as session:
        conversation = session.get(Conversation, payload.thread_id)

        session.add_all([
            Message(
                conversation_id=payload.thread_id,
                role="user",
                content=payload.message,
            ),
            Message(
                conversation_id=payload.thread_id,
                role="assistant",
                content=answer,
            ),
        ])

        if conversation.title == "New chat":
            conversation.title = payload.message[:60]

        conversation.updated_at = datetime.now(timezone.utc)

    return ChatResponse(answer=answer)