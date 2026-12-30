from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from .prompts import RAG_SYSTEM_PROMPT
from .schemas import RAGContext


def generate_answer(
    question: str,
    context: RAGContext,
    *,
    model: BaseChatModel,
) -> str:
    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not context.citations:
        return "I couldn't find relevant information."

    messages = [
        SystemMessage(content=RAG_SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"Question:\n{question}\n\n"
                f"Evidence:\n{context.text}"
            )
        ),
    ]

    response = model.invoke(messages)

    if not isinstance(response.content, str):
        raise RuntimeError("Expected a text response")

    if not response.content.strip():
        raise RuntimeError("Empty model response")

    return response.content