from datetime import datetime
from uuid import UUID
from sqlalchemy import select
from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict
from fastapi import HTTPException
from ..db.models import Message
from typing import Literal
from ..db.models import Conversation
from ..api_schemas import CitationResponse


router = APIRouter(prefix="/api/conversations")



ConversationMode = Literal["knowledge", "general"]


class ConversationCreate(BaseModel):
    mode: ConversationMode = "knowledge"


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    mode: ConversationMode


@router.post("", response_model=ConversationResponse, status_code=201)
def create_conversation(
    request: Request,
    payload: ConversationCreate | None = None,
):
    payload = payload or ConversationCreate()

    with request.app.state.session_factory.begin() as session:
        conversation = Conversation(
            title="New chat",
            mode=payload.mode,
        )
        session.add(conversation)
        session.flush()

        response = ConversationResponse.model_validate(conversation)

    return response


@router.get("", response_model=list[ConversationResponse])
def list_conversations(request: Request):
    with request.app.state.session_factory() as session:
        query = (
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
            .limit(50)
        )

        return list(session.scalars(query).all())



class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime
    citations: list[CitationResponse]



@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def get_messages(conversation_id: UUID, request: Request):
    with request.app.state.session_factory() as session:
        if session.get(Conversation, conversation_id) is None:
            raise HTTPException(404, "Conversation not found")

        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.id.desc())
            .limit(100)
        )

        return list(reversed(session.scalars(query).all()))