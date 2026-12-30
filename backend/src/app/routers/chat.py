import logging
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..api_schemas import CitationResponse
from ..chat import reply_for_mode
from ..db.models import Conversation, Message
from ..rag.citations import CitationValidationError


router = APIRouter(prefix="/api/chat")

logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    thread_id: UUID
    message: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationResponse]


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request):
    factory = request.app.state.session_factory

    # Read conversation configuration
    with factory() as session:
        conversation = session.get(
            Conversation,
            payload.thread_id,
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

        mode = conversation.mode

    # Execute the appropriate chat pipeline
    try:
        result = reply_for_mode(
            mode=mode,
            agent=request.app.state.agent,
            model=request.app.state.rag_model,
            message=payload.message,
            thread_id=str(payload.thread_id),
        )

    except CitationValidationError as exc:
        logger.warning(
            "Citation validation failed for conversation %s",
            payload.thread_id,
        )

        raise HTTPException(
            status_code=502,
            detail="Could not generate an answer with valid citations.",
        ) from exc

    # Convert domain citations into API schemas
    citations = [
        CitationResponse.model_validate(citation)
        for citation in result.citations
    ]

    # Persist the conversation turn atomically
    with factory.begin() as session:
        conversation = session.get(
            Conversation,
            payload.thread_id,
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

        session.add_all([
            Message(
                conversation_id=payload.thread_id,
                role="user",
                content=payload.message,
            ),
            Message(
                conversation_id=payload.thread_id,
                role="assistant",
                content=result.answer,
                citations=[
                    citation.model_dump(mode="json")
                    for citation in citations
                ],
            ),
        ])

        if conversation.title == "New chat":
            conversation.title = payload.message[:60]

        conversation.updated_at = datetime.now(timezone.utc)

    return ChatResponse(
        answer=result.answer,
        citations=citations,
    )