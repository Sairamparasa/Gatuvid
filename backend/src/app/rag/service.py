from .retrieval import retrieve_hybrid
from .schemas import SearchResult

from collections.abc import Callable

from langchain_core.language_models.chat_models import BaseChatModel

from .citations import resolve_citations
from .context import build_context
from .generation import generate_answer
from .schemas import RAGAnswer

CANDIDATE_LIMIT = 20
CONTEXT_LIMIT = 5


def search_knowledge(query: str) -> list[SearchResult]:
    candidates = retrieve_hybrid(
        query,
        limit=CANDIDATE_LIMIT,
    )

    return candidates[:CONTEXT_LIMIT]





def answer_question(
    question: str,
    *,
    model: BaseChatModel,
    token_counter: Callable[[str], int],
    max_context_tokens: int,
) -> RAGAnswer:
    results = search_knowledge(question)

    context = build_context(
        results,
        max_tokens=max_context_tokens,
        token_counter=token_counter,
    )

    answer = generate_answer(
        question,
        context,
        model=model,
    )

    citations = resolve_citations(answer, context)

    return RAGAnswer(
        answer=answer,
        citations=citations,
    )