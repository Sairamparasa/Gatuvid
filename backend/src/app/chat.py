#starting point of the project mini chatgpt

from __future__ import annotations
from collections.abc import Iterator
from langchain_core.language_models.chat_models import BaseChatModel

from .rag.service import answer_question
from .rag.budget import estimate_tokens, EVIDENCE_TOKEN_BUDGET
from dataclasses import dataclass
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage

from .rag.schemas import Citation
from .rag.agent_citations import resolve_agent_citations

@dataclass(frozen=True, slots=True)
class ChatReply:
    answer: str
    citations: tuple[Citation, ...]


SYSTEM = " you are a helpful assistant for creating Gatuvid -( Find the way. Then go) employees . be concise"

def to_messages(history : list[dict])->list[dict]:
    return [{'role':'system','content':SYSTEM} , *history]

def reply_with_sources(
    agent,
    message: str,
    thread_id: str,
) -> ChatReply:
    turn_id = str(uuid4())

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=message, id=turn_id)
            ]
        },
        config={
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 50,
        },
    )

    messages = result["messages"]

    turn_start = next(
        (
            index
            for index, msg in enumerate(messages)
            if msg.id == turn_id
        ),
        None,
    )

    if turn_start is None:
        raise RuntimeError("Current turn not found")

    final = messages[-1]

    if not isinstance(final, AIMessage) or final.tool_calls:
        raise RuntimeError("No completed assistant response")

    answer, citations = resolve_agent_citations(
        final.text,
        messages[turn_start + 1:],
    )

    return ChatReply(
        answer=answer,
        citations=citations,
    )



def reply_for_mode(
    *,
    mode: str,
    agent,
    model: BaseChatModel,
    message: str,
    thread_id: str,
) -> ChatReply:

    if mode == "knowledge":
        result = answer_question(
            message,
            model=model,
            token_counter=estimate_tokens,
            max_context_tokens=EVIDENCE_TOKEN_BUDGET,
        )

        return ChatReply(
            answer=result.answer,
            citations=result.citations,
        )

    if mode == "general":
        return reply_with_sources(
            agent,
            message,
            thread_id,
        )

    raise ValueError(f"Unsupported conversation mode: {mode}")



def reply(agent, message: str, thread_id: str) -> str:
    return reply_with_sources(agent, message, thread_id).answer

def stream_reply(model,history:list[dict])->Iterator[str]:

    for chunk in model.stream(to_messages(history)):
        if chunk.content:
            yield chunk.content